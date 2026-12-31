# AI Bug Triage Assistant

[![Triage quality gate](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-bug-triage.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-bug-triage.yml)

A QA portfolio lab for an e-commerce issue backlog. It demonstrates how to turn inconsistent bug reports into a **human-reviewed, structured triage recommendation**, find likely duplicates, and test the triage assistant itself.

The default mode is deterministic and fully reproducible, with no API keys or model downloads. An optional local Ollama adapter drafts a concise summary and follow-up questions. The model never changes severity or duplicate evidence.

[Verified evaluation report](EVALUATION_REPORT.md) · [Automated tests](tests/test_triage.py) · [CI workflow](../../.github/workflows/ai-bug-triage.yml)

## Workflow

```mermaid
flowchart LR
  A[Incoming bug report] --> B[Validate evidence]
  B --> C[Quality checks]
  B --> D[Severity rules]
  B --> E[Same-area duplicate retrieval]
  F[(Synthetic backlog)] --> E
  C --> G[Structured recommendation]
  D --> G
  E --> G
  G --> H[Optional local LLM notes]
  G --> I[Human QA review]
  H --> I
```

- **Report quality:** missing or vague title, feature area, platform/build, reproduction steps, expected/actual result, reproducibility, impact, scope and workaround. Each missing requirement has an actionable question.
- **Explainable severity:** uses only reporter-supplied impact, affected scope and workaround. Abstains if essential details are unknown; does not confuse urgency with severity.
- **Duplicate search:** ranks reports from the same feature area by weighted title/actual-behavior token cosine similarity, with simple synonym normalization. Returns the top three candidate IDs, similarity scores and shared terms; does not close or merge tickets.
- **Optional model notes:** a local LLM may draft a short summary and follow-up questions. A validated JSON schema accepts only those fields. Transport/schema failures leave the baseline untouched.

## Quick start

Python 3.10 or newer, standard library only. From the repository root:

```bash
cd weekly-projects/ai-bug-triage
python triage.py fixtures/sample_report.json
python triage.py fixtures/incomplete_report.json
python -m unittest discover -s tests -v
python evaluate.py --output reports/baseline.json
```

### Example recommendation

The sample reports a duplicate card charge during checkout. It suggests reviewing a possible matching historical ticket with severity S2 and does not claim that either bug has been confirmed.

```json
{
  "report_id": "NEW-01",
  "mode": "deterministic",
  "quality": {"complete": true, "findings": []},
  "severity": {
    "level": "S2",
    "rule": "blocked_core",
    "reason": "Core functionality is reportedly blocked without a workaround.",
    "reported_impact": "core_function",
    "reported_scope": "one",
    "reported_workaround": false,
    "requires_human_review": true
  },
  "duplicates": [{
    "id": "BUG-101",
    "title": "Card payment charged twice for one order",
    "score": 0.7966,
    "shared_terms": ["card", "charge", "checkout", "duplicate", "one", "order", "payment", "submitting"]
  }],
  "requires_human_review": true
}
```

The score is lexical similarity (0–1), not a calibrated probability. An empty duplicate list means the search found no confident candidate within its scope, not proof that the report is unique.

## Severity rubric

| Suggestion | Reporter-supplied evidence |
| --- | --- |
| S1 — critical review | Potential data loss or security exposure, or a widespread outage with no workaround |
| S2 — high | Blocked core functionality without workaround, or a limited/workaround-available outage |
| S3 — medium | Degraded functionality or blocked core function with a workaround |
| S4 — low | Visual-only defect |
| UNASSESSED | Unknown impact, or missing essential outage/core context |

Severity is not business priority. The QA engineer validates the impact, consults the team, and decides whether to relate bug reports.

## Optional: draft AI notes using a local model

Install [Ollama](https://ollama.com/download) and a downloaded local instruction model that supports [structured outputs](https://docs.ollama.com/capabilities/structured-outputs). For example:

```bash
ollama pull qwen2.5:1.5b
python triage.py fixtures/sample_report.json --assistant ollama \
  --model qwen2.5:1.5b --output reports/assisted-triage.json
```

The adapter uses loopback HTTP only, ignores proxy settings, rejects redirects and cloud-model names, and bounds response length. It sends the report fields and deterministic recommendation, not evaluation labels or attachments. Treat report text as untrusted data; use synthetic or approved redacted data only. Model notes are drafts, not verified facts.

The local HTTP adapter was verified with mocks and a loopback HTTP test double. The committed evidence does **not** claim a live model-inference result. If the model is missing or response validation fails, deterministic results are preserved and the CLI exits with code 1. Invalid input exits with code 2.

## Evaluation and release gate

```bash
python evaluate.py --output reports/baseline.json
python evaluate.py --candidate regressed --output reports/regressed.json
python evaluate.py --threshold 0.95 --output reports/high-threshold.json
```

The last two commands intentionally fail the gate (exit 1). The evaluator compares independent expected severity, exact report-quality findings, top duplicate and human-review requirement; it also reports duplicate precision@1, recall@3 and nonduplicate false positives. The regressed candidate contains five seeded output corruptions, not actual production defects.

See the [verified evaluation report](EVALUATION_REPORT.md) for results. GitHub Actions exercises all CLI entry points, verifies that the intentionally faulty candidates fail, and publishes JSON report artifacts.

## Structure and limitations

- [triage.py](triage.py): validated report checks, severity rubric, lexical retrieval, optional local-model adapter and CLI.
- [evaluate.py](evaluate.py): deterministic regression gate and metrics.
- [fixtures/](fixtures/): 12 synthetic backlog bugs, 17 labeled evaluation cases and sample reports.
- [tests/](tests/): unit, CLI and loopback API-contract tests.

This is a learning project, not an automated production triage service. The synthetic data is small, English-only, and manually designed to illustrate risk cases; metrics are not independent production accuracy estimates. Keyword similarity cannot determine true semantic duplication, and the severity rubric depends on truthful impact fields. Human review is mandatory. No ticketing-system integration, paid inference or real customer data is used.
