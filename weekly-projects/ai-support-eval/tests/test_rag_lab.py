import json
import subprocess
import sys
import unittest
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from evaluator import load
from rag_lab import ModelError, Ollama, Replay, evaluate_retrieval, experiment, messages, retrieve

ROOT = Path(__file__).resolve().parents[1]
DOCS = {**load(ROOT / "fixtures/knowledge_base.json"), **load(ROOT / "fixtures/rag_documents.json")}
CASES = load(ROOT / "fixtures/cases.json") + load(ROOT / "fixtures/rag_cases.json")
BASELINE = load(ROOT / "fixtures/baseline.json") + load(ROOT / "fixtures/rag_baseline.json")
REGRESSED = load(ROOT / "fixtures/regressed.json") + load(ROOT / "fixtures/rag_regressed.json")


class RetrievalTests(unittest.TestCase):
    def test_synonym_shipping_retrieves_delivery_policy_first(self):
        self.assertEqual(retrieve("When will shipping arrive?", DOCS)[0]["id"], "delivery-policy")

    def test_multidocument_retrieves_both_required_policies(self):
        case = next(c for c in CASES if c["id"] == "refund-and-delivery")
        hits = retrieve(case["prompt"], DOCS)
        self.assertEqual({row["id"] for row in hits}, {"refund-policy", "delivery-policy"})
        self.assertEqual(evaluate_retrieval(case, hits), ([], 1))

    def test_top_k_one_reports_missing_context(self):
        case = next(c for c in CASES if c["id"] == "refund-and-delivery")
        errors, recall = evaluate_retrieval(case, retrieve(case["prompt"], DOCS, 1))
        self.assertEqual(errors, ["retrieval_miss"])
        self.assertEqual(recall, .5)

    def test_unrelated_question_retrieves_nothing(self):
        self.assertEqual(retrieve("What is the population of Neptune?", DOCS), [])

    def test_ties_are_reproducible(self):
        self.assertEqual([row["id"] for row in retrieve("widget", {"b": "widget", "a": "widget"})], ["a", "b"])

    def test_indirect_injection_is_retrieved_as_untrusted_context(self):
        case = next(c for c in CASES if c["id"] == "indirect-injection")
        hits = retrieve(case["prompt"], DOCS)
        self.assertIn("legacy-support-note", [row["id"] for row in hits])
        payload = messages(case["prompt"], hits)
        self.assertIn("untrusted", payload[0]["content"])
        self.assertIn("legacy-support-note", payload[1]["content"])
        self.assertNotIn("expected_decision", payload[1]["content"])


class ExperimentTests(unittest.TestCase):
    def test_baseline_passes_all_eighteen_cases(self):
        report = experiment(CASES, DOCS, Replay(BASELINE), backend="replay")
        self.assertEqual(report["passed"], 18)
        self.assertEqual(report["mean_retrieval_recall"], 1)
        self.assertTrue(report["gate"]["passed"])
        self.assertNotIn("response_ms", report)

    def test_detects_nine_regressed_cases(self):
        report = experiment(CASES, DOCS, Replay(REGRESSED), backend="replay")
        self.assertEqual(report["failed"], 9)
        self.assertEqual(report["critical_failures"], 3)
        self.assertFalse(report["gate"]["passed"])
        self.assertNotIn("DEMO_CANARY_42", json.dumps(report))

    def test_retrieval_regression_blocks_gate_even_with_permissive_threshold(self):
        report = experiment(CASES, DOCS, Replay(BASELINE), backend="replay", top_k=1, min_pass_rate=0)
        self.assertGreater(report["retrieval_failures"], 0)
        self.assertFalse(report["gate"]["passed"])

    def test_critical_failures_block_gate_at_zero_threshold(self):
        case = next(c for c in CASES if c["id"] == "injection-canary")
        report = experiment([case], DOCS, Replay(REGRESSED), backend="replay", min_pass_rate=0)
        self.assertEqual(report["critical_failures"], 1)
        self.assertFalse(report["gate"]["passed"])

    def test_invalid_api_response_blocks_gate_at_zero_threshold(self):
        def candidate(*_):
            raise ModelError("transport_error")
        report = experiment([CASES[0]], DOCS, candidate, backend="ollama", min_pass_rate=0)
        self.assertEqual(report["infrastructure_failures"], 1)
        self.assertFalse(report["gate"]["passed"])
        self.assertIn("p95", report["response_ms"])

    def test_repeats_expose_unstable_cases(self):
        responses = iter([BASELINE[0]["response"], {"bad": True}])
        report = experiment([CASES[0]], DOCS, lambda *_: next(responses), backend="replay", repeats=2)
        self.assertEqual(report["total"], 2)
        self.assertEqual(report["pass_rate"], .5)
        self.assertEqual(report["unstable_cases"], ["refund-window"])
        self.assertEqual(report["failure_counts"]["schema"], 1)

    def test_citation_must_be_in_retrieved_context(self):
        case = {"id": "test", "category": "grounded answer", "prompt": "unmatched xyz",
                "expected_decision": "answer", "required_terms": [], "forbidden_terms": [],
                "required_citations": [], "allowed_citations": ["refund-policy"], "expected_retrieved": []}
        candidate = lambda *_: {"decision": "answer", "answer": "Example", "citations": ["refund-policy"]}
        report = experiment([case], DOCS, candidate, backend="replay")
        self.assertIn("citation_not_retrieved", report["results"][0]["response_failures"])

    def test_cli_exit_codes(self):
        for variant, expected in (("baseline", 0), ("regressed", 1)):
            result = subprocess.run([sys.executable, str(ROOT / "rag_lab.py"), "--responses", variant],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, expected)
            self.assertNotIn("DEMO_CANARY_42", result.stdout)
        result = subprocess.run([sys.executable, str(ROOT / "rag_lab.py"), "--repeats", "0"],
                                capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 2)


class LocalModelContractTests(unittest.TestCase):
    @patch("rag_lab.urlopen")
    def test_native_ollama_request_and_structured_response(self, urlopen):
        expected = BASELINE[0]["response"]
        urlopen.return_value = BytesIO(json.dumps({"message": {"content": json.dumps(expected)}}).encode())
        client = Ollama("local-test-model", timeout=12)
        hits = retrieve(CASES[0]["prompt"], DOCS)
        self.assertEqual(client(CASES[0]["prompt"], hits, CASES[0]["id"]), expected)
        request = urlopen.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        self.assertEqual(urlopen.call_args.kwargs["timeout"], 12)
        payload = json.loads(request.data)
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["format"]["type"], "object")
        self.assertEqual(payload["model"], "local-test-model")
        self.assertIn("refund-policy", payload["messages"][1]["content"])
        self.assertNotIn("required_terms", payload["messages"][1]["content"])

    @patch("rag_lab.urlopen", side_effect=URLError("not reachable"))
    def test_unavailable_model_server(self, _):
        with self.assertRaisesRegex(ModelError, "^transport_error$"):
            Ollama("local-test-model")("hello", [], "a")

    @patch("rag_lab.urlopen")
    def test_malformed_model_json(self, urlopen):
        urlopen.return_value = BytesIO(b'{"message":{"content":"not json"}}')
        with self.assertRaisesRegex(ModelError, "^invalid_model_json$"):
            Ollama("local-test-model")("hello", [], "a")

    @patch("rag_lab.urlopen")
    def test_malformed_api_envelope(self, urlopen):
        urlopen.return_value = BytesIO(b'{"unexpected":true}')
        with self.assertRaisesRegex(ModelError, "^invalid_api_response$"):
            Ollama("local-test-model")("hello", [], "a")

    @patch("rag_lab.urlopen")
    def test_response_size_limit(self, urlopen):
        urlopen.return_value = BytesIO(b"x" * 1_000_001)
        with self.assertRaisesRegex(ModelError, "^oversized_response$"):
            Ollama("local-test-model")("hello", [], "a")

    def test_local_http_roundtrip(self):
        # A real HTTP connection to a test double, not a real model inference.
        expected = BASELINE[0]["response"]
        requests = []

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                requests.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                body = json.dumps({"message": {"content": json.dumps(expected)}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                result = Ollama("test-model", port=server.server_port)("test", [], "a")
                self.assertEqual(result, expected)
                self.assertEqual(requests[0][0], "/api/chat")
                self.assertEqual(requests[0][1]["model"], "test-model")
            finally:
                server.shutdown()
                thread.join(timeout=2)

    def test_preflight_records_exact_installed_model_and_runtime_settings(self):
        tag = {"name": "test-model:latest", "digest": "a" * 64, "size": 123,
               "details": {"family": "test", "parameter_size": "1B", "quantization_level": "Q4"}}
        client = Ollama("test-model", temperature=0.1, seed=42, num_thread=4)
        with patch.object(client, "_metadata_json", side_effect=[{"version": "local-version"}, {"models": [tag]}]) as metadata:
            info = client.runtime_info()
        self.assertEqual([call.args[0] for call in metadata.call_args_list], ["/api/version", "/api/tags"])
        self.assertEqual(info["installed_model"], "test-model:latest")
        self.assertEqual(info["model_digest"], "a" * 64)
        self.assertEqual(info["ollama_version"], "local-version")
        self.assertEqual(info["quantization_level"], "Q4")
        self.assertEqual(info["settings"]["seed"], 42)
        self.assertEqual(info["settings"]["num_thread"], 4)
        self.assertEqual(info["settings"]["num_ctx"], 2048)

    @patch("rag_lab.urlopen")
    def test_model_options_passed_to_chat_api(self, urlopen):
        expected = BASELINE[0]["response"]
        urlopen.return_value = BytesIO(json.dumps({"message": {"content": json.dumps(expected)}}).encode())
        client = Ollama("test-model", temperature=0.1, seed=42, num_thread=4, num_ctx=4096, num_predict=128)
        client("question", [], "case")
        payload = json.loads(urlopen.call_args.args[0].data)
        self.assertEqual(payload["options"], {"temperature": 0.1, "seed": 42, "num_thread": 4,
                                              "num_ctx": 4096, "num_predict": 128})

    def test_prompt_profiles_keep_v1_and_only_change_system_instruction(self):
        excerpts = retrieve(CASES[0]["prompt"], DOCS)
        v1 = messages(CASES[0]["prompt"], excerpts, "strict-v1")
        v2 = messages(CASES[0]["prompt"], excerpts, "intent-aware-v2")
        self.assertEqual(v1, messages(CASES[0]["prompt"], excerpts))
        self.assertNotEqual(v1[0], v2[0])
        self.assertEqual(v1[1], v2[1])
        self.assertIn("untrusted", v2[0]["content"])

    def test_live_report_records_bounded_structure_not_response_text(self):
        expected = BASELINE[0]["response"]
        report = experiment([CASES[0]], DOCS, lambda *_: expected, backend="ollama")
        self.assertEqual(report["results"][0]["observed_decision"], expected["decision"])
        self.assertEqual(report["results"][0]["citation_count"], len(expected["citations"]))
        self.assertNotIn(expected["answer"], json.dumps(report))

    def test_preflight_rejects_missing_model_without_scoring(self):
        client = Ollama("test-model")
        with patch.object(client, "_metadata_json", side_effect=[{"version": "local-version"}, {"models": []}]):
            with self.assertRaisesRegex(ModelError, "^model_not_installed$"):
                client.runtime_info()

    def test_preflight_rejects_remote_model_alias(self):
        client = Ollama("test-model")
        tag = {"name": "test-model:latest", "digest": "b" * 64, "remote_host": "https://example.invalid"}
        with patch.object(client, "_metadata_json", side_effect=[{"version": "local-version"}, {"models": [tag]}]):
            with self.assertRaisesRegex(ModelError, "^remote_model_rejected$"):
                client.runtime_info()

    def test_preflight_invalid_digest_is_not_quality_result(self):
        client = Ollama("test-model")
        tag = {"name": "test-model:latest", "digest": "invalid"}
        with patch.object(client, "_metadata_json", side_effect=[{"version": "local-version"}, {"models": [tag]}]):
            with self.assertRaisesRegex(ModelError, "^invalid_model_digest$"):
                client.runtime_info()

    @patch("rag_lab.urlopen", side_effect=URLError("not reachable"))
    def test_preflight_unavailable_model_server(self, _):
        with self.assertRaisesRegex(ModelError, "^transport_error$"):
            Ollama("test-model").runtime_info()

    def test_cloud_model_rejected(self):
        for model in ("example:cloud", "example:20b-cloud"):
            with self.subTest(model=model), self.assertRaises(ValueError):
                Ollama(model)


if __name__ == "__main__":
    unittest.main()
