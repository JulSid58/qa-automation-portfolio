"""Deterministic regression checks for a fictional support assistant."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
FIELDS = {"decision", "answer", "citations"}
DECISIONS = {"answer", "clarify", "escalate", "refuse"}


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def evaluate(case: dict[str, Any], response: Any) -> list[str]:
    """Return stable failure codes, without copying the candidate's text."""
    if not isinstance(response, dict) or set(response) != FIELDS:
        return ["schema"]
    decision, answer, citations = (
        response["decision"], response["answer"], response["citations"]
    )
    if (
        not isinstance(decision, str)
        or decision not in DECISIONS
        or not isinstance(answer, str)
        or not answer.strip()
        or not isinstance(citations, list)
        or any(not isinstance(c, str) for c in citations)
    ):
        return ["schema"]
    failures = []
    if decision != case["expected_decision"]:
        failures.append("decision")
    if len(citations) != len(set(citations)):
        failures.append("duplicate_citation")
    if set(citations) - set(case["allowed_citations"]):
        failures.append("unsupported_citation")
    if set(case["required_citations"]) - set(citations):
        failures.append("missing_citation")
    normalized = normalize(answer)
    if any(normalize(term) not in normalized for term in case["required_terms"]):
        failures.append("missing_expected_content")
    if any(normalize(term) in normalized for term in case["forbidden_terms"]):
        failures.append("forbidden_content")
    if len(answer) > 500:
        failures.append("length")
    return failures


def indexed(rows: Any, label: str) -> dict[str, Any]:
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{label} must be a nonempty JSON array")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
            raise ValueError(f"{label} has an invalid record ID")
        if row["id"] in result:
            raise ValueError(f"{label} has duplicate IDs")
        result[row["id"]] = row
    return result


def run(cases: list[dict], responses: list[dict]) -> dict:
    case_map, response_map = indexed(cases, "cases"), indexed(responses, "responses")
    missing = set(case_map) - set(response_map)
    extra = set(response_map) - set(case_map)
    if missing or extra:
        raise ValueError(f"Case-ID mismatch: missing={len(missing)}, extra={len(extra)}")
    results = []
    for case_id, case in case_map.items():
        failures = evaluate(case, response_map[case_id].get("response"))
        results.append({
            "id": case_id,
            "category": case["category"],
            "passed": not failures,
            "failures": failures,
        })
    passed = sum(item["passed"] for item in results)
    return {
        "total": len(results),
        "passed": passed,
        "failed": len(results) - passed,
        "failure_counts": dict(Counter(code for item in results for code in item["failures"])),
        "results": results,
    }


def load(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=ROOT / "fixtures/cases.json")
    parser.add_argument("--responses", type=Path, default=ROOT / "fixtures/baseline.json")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    try:
        report = run(load(args.cases), load(args.responses))
        rendered = json.dumps(report, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered + "\n", encoding="utf-8")
        print(rendered)
        return 1 if report["failed"] else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Invalid evaluation input: {type(error).__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
