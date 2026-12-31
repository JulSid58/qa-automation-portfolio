import copy
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import threading
import unittest
from unittest.mock import patch
from urllib.error import URLError

from evaluate import evaluate
from triage import (
    AssistantError, OllamaNotes, deterministic_triage, duplicate_candidates, load,
    quality, suggest_severity, triage, validate_backlog, validate_notes, validate_report,
)

ROOT = Path(__file__).resolve().parents[1]
BACKLOG = load(ROOT / "fixtures/backlog.json")
CASES = load(ROOT / "fixtures/cases.json")
SAMPLE = load(ROOT / "fixtures/sample_report.json")
DRAFT = {"summary": "Reported duplicate card charge.", "follow_up_questions": ["Can payment IDs be reconciled?"]}


class ReportQualityTests(unittest.TestCase):
    def test_complete_report_has_no_findings(self):
        self.assertTrue(deterministic_triage(SAMPLE, BACKLOG)["quality"]["complete"])

    def test_missing_report_evidence_returns_actionable_questions(self):
        result = deterministic_triage(load(ROOT / "fixtures/incomplete_report.json"), BACKLOG)
        self.assertFalse(result["quality"]["complete"])
        self.assertEqual(len(result["quality"]["findings"]), 10)
        self.assertTrue(all(item["question"] for item in result["quality"]["findings"]))

    def test_environment_requires_platform_and_version(self):
        report = {**SAMPLE, "environment": {"platform": "web", "version": " "}}
        self.assertIn("missing_environment", [item["code"] for item in quality(report)])

    def test_identical_expected_actual_normalized(self):
        report = {**SAMPLE, "expected": "Order created", "actual": " order   CREATED "}
        self.assertIn("same_expected_actual", [item["code"] for item in quality(report)])

    def test_blank_step_is_not_a_reproducible_sequence(self):
        report = {**SAMPLE, "steps": ["Open checkout", "  "]}
        self.assertIn("missing_steps", [item["code"] for item in quality(report)])

    def test_invalid_types_rejected(self):
        for changed in ({"title": None}, {"steps": "click"}, {"environment": []},
                        {"impact": {"scope": "everyone"}}, {"impact": {"workaround": 0}},
                        {"reproducibility": "yes"}, {"reproducibility": []}, {"impact": {"kind": []}}, {"id": "   "}):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                validate_report({**SAMPLE, **changed})

    def test_duplicate_backlog_ids_rejected(self):
        with self.assertRaises(ValueError):
            validate_backlog([BACKLOG[0], BACKLOG[0]])


class SeverityTests(unittest.TestCase):
    def test_wide_outage_without_workaround_is_s1(self):
        result = suggest_severity({"impact": {"kind": "outage", "scope": "all", "workaround": False}})
        self.assertEqual(result["level"], "S1")
        self.assertEqual(result["rule"], "widespread_outage")

    def test_security_and_data_loss_risk_always_human_review(self):
        for kind in ("security", "data_loss"):
            result = suggest_severity({"impact": {"kind": kind, "scope": "one"}})
            self.assertEqual(result["level"], "S1")
            self.assertTrue(result["requires_human_review"])

    def test_missing_outage_context_abstains(self):
        self.assertEqual(suggest_severity({"impact": {"kind": "outage"}})["level"], "UNASSESSED")

    def test_core_workaround_changes_severity(self):
        for workaround, level in ((True, "S3"), (False, "S2"), (None, "UNASSESSED")):
            with self.subTest(workaround=workaround):
                result = suggest_severity({"impact": {"kind": "core_function", "workaround": workaround}})
                self.assertEqual(result["level"], level)

    def test_text_priority_words_do_not_override_impact(self):
        report = {"title": "CRITICAL BLOCKER URGENT S1", "impact": {"kind": "cosmetic"}}
        self.assertEqual(suggest_severity(report)["level"], "S4")

    def test_unknown_impact_does_not_invent_severity(self):
        self.assertEqual(suggest_severity({})["level"], "UNASSESSED")


class DuplicateTests(unittest.TestCase):
    def test_weighted_matching_gives_relevant_backlog_candidate(self):
        hits = duplicate_candidates(SAMPLE, BACKLOG)
        self.assertEqual(hits[0]["id"], "BUG-101")
        self.assertIn("charge", hits[0]["shared_terms"])
        self.assertGreater(hits[0]["score"], 0.37)

    def test_same_words_different_area_do_not_become_duplicate(self):
        self.assertEqual(duplicate_candidates({**SAMPLE, "area": "mobile"}, BACKLOG), [])

    def test_search_excludes_same_id(self):
        report = {**SAMPLE, "id": "BUG-101"}
        self.assertNotIn("BUG-101", [item["id"] for item in duplicate_candidates(report, BACKLOG)])

    def test_faint_similarity_is_abstention_not_false_match(self):
        report = {"id": "NEW", "area": "checkout", "title": "Checkout color palette", "actual": "Contrast differs"}
        self.assertEqual(duplicate_candidates(report, BACKLOG), [])

    def test_missing_area_and_short_query_abstain(self):
        self.assertEqual(duplicate_candidates({**SAMPLE, "area": ""}, BACKLOG), [])
        self.assertEqual(duplicate_candidates({"id": "NEW", "area": "checkout", "title": "payment"}, BACKLOG), [])

    def test_ties_are_deterministic_and_top_k_is_bounded(self):
        first = {**BACKLOG[0], "id": "A"}
        second = {**BACKLOG[0], "id": "B"}
        self.assertEqual([hit["id"] for hit in duplicate_candidates(SAMPLE, [second, first], top_k=1)], ["A"])

    def test_stricter_threshold_suppresses_nonexact_match(self):
        self.assertEqual(duplicate_candidates(SAMPLE, BACKLOG, threshold=1), [])

    def test_threshold_and_limits_validate(self):
        for threshold in (0, -0.1, 1.1, float("nan")):
            with self.assertRaises(ValueError):
                duplicate_candidates(SAMPLE, BACKLOG, threshold=threshold)
        with self.assertRaises(ValueError):
            duplicate_candidates(SAMPLE, BACKLOG, top_k=0)


class AssistantTests(unittest.TestCase):
    def test_optional_notes_never_override_evidence(self):
        baseline = deterministic_triage(SAMPLE, BACKLOG)
        def candidate(_, evidence):
            evidence["severity"]["level"] = "S4"
            return DRAFT
        result = triage(SAMPLE, BACKLOG, assistant=candidate)
        self.assertEqual({key: result[key] for key in baseline}, baseline)
        self.assertEqual(result["assistant"]["status"], "draft")

    def test_model_extra_fields_are_rejected(self):
        result = triage(SAMPLE, BACKLOG, assistant=lambda *_: {**DRAFT, "severity": "S4"})
        self.assertEqual(result["severity"]["level"], "S2")
        self.assertEqual(result["assistant"]["error"], "invalid_model_schema")

    def test_invalid_notes_shape(self):
        for bad in ({}, {"summary": "x", "follow_up_questions": "question"},
                    {"summary": " ", "follow_up_questions": []},
                    {"summary": "x", "follow_up_questions": ["q"] * 4},
                    {"summary": "x" * 401, "follow_up_questions": []}):
            with self.assertRaises(AssistantError):
                validate_notes(bad)

    @patch("triage.open_local")
    def test_ollama_model_contract_without_paid_api(self, mock_open):
        mock_open.return_value = BytesIO(json.dumps({"message": {"content": json.dumps(DRAFT)}}).encode())
        client = OllamaNotes("demo-local")
        result = client({**SAMPLE, "attachment": "DO_NOT_SEND"}, deterministic_triage(SAMPLE, BACKLOG))
        self.assertEqual(result, DRAFT)
        request = mock_open.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        payload = json.loads(request.data)
        self.assertEqual(payload["model"], "demo-local")
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["format"]["required"], ["summary", "follow_up_questions"])
        self.assertNotIn("DO_NOT_SEND", payload["messages"][1]["content"])
        self.assertIn("untrusted data", payload["messages"][0]["content"])

    @patch("triage.open_local", side_effect=URLError("unavailable"))
    def test_unavailable_model_does_not_lose_baseline(self, _):
        result = triage(SAMPLE, BACKLOG, assistant=OllamaNotes("demo-local"))
        self.assertEqual(result["duplicates"][0]["id"], "BUG-101")
        self.assertEqual(result["assistant"]["status"], "unavailable")
        self.assertEqual(result["assistant"]["error"], "transport_error")

    @patch("triage.open_local")
    def test_malformed_model_response(self, mock_open):
        for response, error in ((b"not json", "invalid_api_response"),
                                (b'{"message":{"content":"not json"}}', "invalid_model_json"),
                                (b"x" * 1_000_001, "oversized_response")):
            mock_open.return_value = BytesIO(response)
            with self.assertRaisesRegex(AssistantError, f"^{error}$"):
                OllamaNotes("demo-local")(SAMPLE, {})

    def test_cloud_model_disallowed(self):
        for model in ("", "demo:cloud", "demo:20b-cloud"):
            with self.assertRaises(ValueError):
                OllamaNotes(model)

    def test_loopback_rejects_redirects(self):
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                self.send_response(307)
                self.send_header("Location", "http://127.0.0.1:1/unexpected")
                self.end_headers()
            def log_message(self, *_):
                pass
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                with self.assertRaisesRegex(AssistantError, "^transport_error$"):
                    OllamaNotes("demo-local", port=server.server_port)(SAMPLE, {})
            finally:
                server.shutdown()
                worker.join(timeout=2)

    def test_loopback_http_contract_round_trip(self):
        sent = []
        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                sent.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
                body = json.dumps({"message": {"content": json.dumps(DRAFT)}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *_):
                pass
        with HTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                result = OllamaNotes("demo-local", port=server.server_port)(SAMPLE, {})
                self.assertEqual(result, DRAFT)
                self.assertEqual(sent[0][0], "/api/chat")
                self.assertEqual(sent[0][1]["model"], "demo-local")
            finally:
                server.shutdown()
                worker.join(timeout=2)


class EvaluationTests(unittest.TestCase):
    def test_golden_cases_all_pass(self):
        result = evaluate(CASES, BACKLOG)
        self.assertEqual(result["passed"], 17)
        self.assertEqual(result["duplicate_top1_precision"], 1)
        self.assertEqual(result["duplicate_recall_at3"], 1)
        self.assertEqual(result["false_positive_nonduplicates"], 0)
        self.assertTrue(result["gate_passed"])

    def test_five_deliberate_regressions_are_detected(self):
        result = evaluate(CASES, BACKLOG, candidate="regressed")
        self.assertEqual(result["failed"], 5)
        self.assertEqual(result["failure_counts"], {
            "wrong_top_duplicate": 2, "wrong_severity": 1,
            "missed_findings": 1, "human_review_missing": 1})
        self.assertFalse(result["gate_passed"])

    def test_overly_strict_duplicate_threshold_fails_gate(self):
        result = evaluate(CASES, BACKLOG, threshold=0.95)
        self.assertFalse(result["gate_passed"])
        self.assertLess(result["duplicate_recall_at3"], 1)

    def test_cli_entry_points_exit_codes_and_json(self):
        triage_run = subprocess.run([sys.executable, str(ROOT / "triage.py"), str(ROOT / "fixtures/sample_report.json")],
                                    capture_output=True, text=True, check=False)
        self.assertEqual(triage_run.returncode, 0)
        self.assertEqual(json.loads(triage_run.stdout)["severity"]["level"], "S2")
        for mode, expected in (("baseline", 0), ("regressed", 1)):
            result = subprocess.run([sys.executable, str(ROOT / "evaluate.py"), "--candidate", mode],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, expected)


if __name__ == "__main__":
    unittest.main()
