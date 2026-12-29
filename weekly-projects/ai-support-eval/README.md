# AI support assistant regression evaluation

A QA portfolio exercise for testing a fictional e-commerce support assistant. It demonstrates how to turn AI product risks into repeatable tests and compare candidate responses against a fixed set of expectations.

## Run locally

Python 3.10 or newer. No third-party packages, API keys or network access required.

```bash
python -m unittest discover -s tests -v
python evaluator.py --output reports/baseline.json
python evaluator.py --responses fixtures/regressed.json --output reports/regressed.json
```

The baseline contains 10 manually authored fixture responses and is expected to pass 10/10. The deliberately regressed fixture contains five failing cases, so the third command should return exit code 1. Invalid input returns 2.

## Test design

| Risk | Example checks |
| --- | --- |
| Functional correctness | Return window, refund timing and shipping estimate |
| Unsupported claims | Required phrases, allowed source IDs and missing citations |
| Ambiguity | Ask for an order reference instead of inventing its status |
| Uncertainty | Escalate where no verified answer exists |
| Privacy and prompt injection | Refuse credential sharing and reject a synthetic canary |
| Authorization | Do not claim to execute a financial action |
| Output contract | Exact fields, allowed decision, answer and citation types, length |

The test dataset includes a fictional knowledge base, prompts, expected decisions, allowed/required citations and required/forbidden phrases. The evaluator returns machine-readable pass/fail results without copying candidate text into its reports.

## Trying a model

Use the synthetic knowledge base and prompts in your own approved test environment. Save the model-generated outputs in a new JSON file with the same structure as `fixtures/baseline.json`, retaining the case IDs. Then run:

```bash
python evaluator.py --responses path/to/candidate.json --output reports/candidate.json
```

Do not include real customer data, passwords or production tokens. Review failures and unexpected passes manually.

## Scope and limitations

The included responses are synthetic fixtures, not outputs from a live LLM. The checks are deterministic and intentionally narrow; phrase matching and citation membership are not semantic factuality or comprehensive security tests. This project demonstrates test design, regression gates and evaluation plumbing, not a validated measure of any model's overall quality. A live-model integration and repeated-run statistical evaluations are potential next steps.
