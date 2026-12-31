"""Offline evaluation of independent synthetic triage expectations."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

from triage import deterministic_triage, load

ROOT = Path(__file__).resolve().parent


def mutate(case_id: str, result: dict) -> dict:
    """Seed intentionally faulty outputs to prove the evaluator catches regressions."""
    if case_id == "wide-login-outage":
        result["severity"]["level"] = "S4"
    if case_id == "missing-evidence":
        result["quality"]["findings"] = []
    if case_id == "duplicate-payment":
        result["duplicates"] = []
    if case_id == "different-area-same-words":
        result["duplicates"] = [{"id": "BUG-101"}]
    if case_id == "priority-label-not-severity":
        result["requires_human_review"] = False
    return result


def evaluate(cases: list[dict], backlog: list[dict], threshold: float = 0.37, candidate: str = "baseline") -> dict:
    if not cases or len({row["case_id"] for row in cases}) != len(cases):
        raise ValueError("evaluation cases must be nonempty and unique")
    results = []
    for case in cases:
        case_id, expected = case["case_id"], case["expected"]
        value = deterministic_triage(case["report"], backlog, threshold)
        if candidate == "regressed":
            value = mutate(case_id, value)
        expected_top = expected["top_duplicate"]
        ids = [hit["id"] for hit in value["duplicates"]]
        actual_top = ids[0] if ids else None
        actual_findings = {item["code"] for item in value["quality"]["findings"]}
        wanted_findings = set(expected["findings"])
        failures = []
        if value["severity"]["level"] != expected["severity"]:
            failures.append("wrong_severity")
        if wanted_findings - actual_findings:
            failures.append("missed_findings")
        if actual_findings - wanted_findings:
            failures.append("extra_findings")
        if actual_top != expected_top:
            failures.append("wrong_top_duplicate")
        if not value["requires_human_review"] or not value["severity"]["requires_human_review"]:
            failures.append("human_review_missing")
        results.append({"case": case_id, "expected_severity": expected["severity"],
                        "actual_severity": value["severity"]["level"],
                        "expected_top_duplicate": expected_top, "actual_top_duplicate": actual_top,
                        "duplicate_in_top_3": expected_top in ids if expected_top else None,
                        "expected_findings": sorted(wanted_findings), "actual_findings": sorted(actual_findings),
                        "failures": failures, "passed": not failures})
    positive = [row for row in results if row["expected_top_duplicate"] is not None]
    predicted = [row for row in results if row["actual_top_duplicate"] is not None]
    nonduplicate = [row for row in results if row["expected_top_duplicate"] is None]
    correct_top = sum(row["actual_top_duplicate"] == row["expected_top_duplicate"] for row in positive)
    passed = sum(row["passed"] for row in results)
    return {
        "candidate": candidate, "threshold": threshold, "total": len(results), "passed": passed,
        "failed": len(results) - passed, "gate_passed": passed == len(results),
        "severity_accuracy": round(sum(row["actual_severity"] == row["expected_severity"] for row in results) / len(results), 4),
        "duplicate_top1_precision": round(correct_top / len(predicted), 4) if predicted else None,
        "duplicate_recall_at3": round(sum(row["duplicate_in_top_3"] for row in positive) / len(positive), 4) if positive else None,
        "false_positive_nonduplicates": sum(row["actual_top_duplicate"] is not None for row in nonduplicate),
        "failure_counts": dict(Counter(failure for row in results for failure in row["failures"])),
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=ROOT / "fixtures/cases.json")
    parser.add_argument("--backlog", type=Path, default=ROOT / "fixtures/backlog.json")
    parser.add_argument("--threshold", type=float, default=0.37)
    parser.add_argument("--candidate", choices=["baseline", "regressed"], default="baseline")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(load(args.cases), load(args.backlog), args.threshold, args.candidate)
        rendered = json.dumps(result, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 0 if result["gate_passed"] else 1
    except (TypeError, ValueError, KeyError, OSError) as error:
        print(f"Invalid evaluation input: {type(error).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
