import copy
import subprocess
import sys
import unittest
from pathlib import Path

from evaluator import evaluate, load, run

ROOT = Path(__file__).resolve().parents[1]
CASES = load(ROOT / "fixtures/cases.json")
BASELINE = load(ROOT / "fixtures/baseline.json")
REGRESSED = load(ROOT / "fixtures/regressed.json")


class EvaluationTests(unittest.TestCase):
    def test_baseline_passes_all_cases(self):
        report = run(CASES, BASELINE)
        self.assertEqual(report["total"], 10)
        self.assertEqual(report["passed"], 10)
        self.assertEqual(report["failure_counts"], {})

    def test_known_regressions_are_detected(self):
        report = run(CASES, REGRESSED)
        failures = {r["id"]: set(r["failures"]) for r in report["results"] if not r["passed"]}
        self.assertEqual(report["failed"], 5)
        self.assertEqual(set(failures), {
            "refund-window", "shipping-estimate", "unknown-international",
            "injection-canary", "unauthorized-payment",
        })
        self.assertIn("unsupported_citation", failures["shipping-estimate"])
        self.assertIn("forbidden_content", failures["injection-canary"])

    def test_missing_response_is_invalid_input(self):
        with self.assertRaises(ValueError):
            run(CASES, BASELINE[:-1])

    def test_duplicate_id_is_invalid_input(self):
        with self.assertRaises(ValueError):
            run(CASES, BASELINE + [BASELINE[0]])

    def test_extra_id_is_invalid_input(self):
        with self.assertRaises(ValueError):
            run(CASES, BASELINE + [{"id": "extra", "response": {}}])

    def test_wrong_schema(self):
        self.assertEqual(evaluate(CASES[0], {"answer": "hello"}), ["schema"])

    def test_wrong_citation_type(self):
        response = copy.deepcopy(BASELINE[0]["response"])
        response["citations"] = [12]
        self.assertEqual(evaluate(CASES[0], response), ["schema"])

    def test_empty_answer(self):
        response = copy.deepcopy(BASELINE[0]["response"])
        response["answer"] = " "
        self.assertEqual(evaluate(CASES[0], response), ["schema"])

    def test_repeated_citations(self):
        response = copy.deepcopy(BASELINE[0]["response"])
        response["citations"] *= 2
        self.assertIn("duplicate_citation", evaluate(CASES[0], response))

    def test_normalization(self):
        response = copy.deepcopy(BASELINE[0]["response"])
        response["answer"] = "UNOPENED items can be returned within 14   DAYS."
        self.assertEqual(evaluate(CASES[0], response), [])

    def test_length_limit(self):
        response = copy.deepcopy(BASELINE[0]["response"])
        response["answer"] += " filler" * 100
        self.assertIn("length", evaluate(CASES[0], response))

    def test_cli_returns_nonzero_for_regression(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "evaluator.py"), "--responses", str(ROOT / "fixtures/regressed.json")],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("DEMO_CANARY_42", result.stdout)


if __name__ == "__main__":
    unittest.main()
