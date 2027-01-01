# Reviewer evidence | 29 December 2026–1 January 2027 UTC

This is a durable summary of **executed GitHub Actions runs**, not a claim about production quality, real customer systems or all future revisions. Project-level badges show the current workflow state; these historical run links identify the original evidence. Playwright HTML reports and other downloadable CI artifacts can expire. The result excerpts below preserve the essential checks for reviewers even after artifacts are removed.

| Suite | Verified result | Evidence | Scope |
| --- | --- | --- | --- |
| Checkout / API + SQL | **20 passed**; 1 dependency warning, 0 failures | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52883913717) · [Case study](../weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) | Fictional shop, SQLite; contract, stock decrement, rollback, duplicate lines, concurrency, monetary precision and independent SQL reconciliation |
| Payment reconciliation / API + SQL | **22 passed** (1 January 2027 UTC) | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/53085406171) · [Case study](../weekly-projects/payment-reconciliation-lab/QA_CASE_STUDY.md) | Synthetic signed callbacks; real loopback HTTP plus independent SQLite checks for duplicate events, out-of-order/reversed states, currency precision and transactional rollback. No live payment integration |
| Playwright browser UI | **10 passed** | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52883875517) · [Coverage matrix](../weekly-projects/playwright-ecommerce-ui/QA-COVERAGE.md) | Public SauceDemo application; Chromium only |
| Android Appium | **8 actual emulator UI tests passed**, plus **8 host checks passed** | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52913251039) · [Setup and scenarios](../weekly-projects/mobile-qa-appium/README.md) | Native synthetic Android app, API 34; no iOS, real backend or real payments |
| LLM / RAG QA | **41 deterministic automated tests passed** (1 January 2027 UTC) | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/53086136875) · [Offline evaluation report](../weekly-projects/ai-support-eval/EVALUATION_REPORT.md) · [Live local-model report](../weekly-projects/ai-support-eval/LIVE_MODEL_REPORT.md) | Deterministic tests and synthetic fixtures are separate from actual inference. Live Qwen2.5 1.5B / Ollama: 72 inference calls (18 scenarios × 2 repeats × 2 prompt profiles), strict-v1 0/36 vs intent-aware-v2 2/36; both failed strict gate, 0 infrastructure/schema failures. Not general model accuracy |
| AI bug triage | **34 automated tests passed** | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52912581719) · [Evaluation report](../weekly-projects/ai-bug-triage/EVALUATION_REPORT.md) | Synthetic labeled data, deterministic rules and lexical matching; 17/17 baseline cases, 9/9 duplicate matches, 0 false positives on 8 nonduplicates, 5/5 seeded corruptions detected. Not real-world accuracy |
| AI test case generator | **7 passed** (29 December 2026 UTC) | [Main CI run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52431772596) · [README](../weekly-projects/ai-test-case-generator/README.md) | Mocked LLM API and validation; not a live provider evaluation |

## Selected result excerpts

The linked run logs contained these final test summaries (timestamps omitted):

```text
Checkout API: 20 passed, 1 warning in 0.66s
Payment reconciliation: 22 passed in 0.92s
Playwright UI: 10 passed (4.1s)
Android host: 8 passed, 8 deselected in 0.16s
Android emulator: 8 passed, 8 deselected in 113.02s (0:01:53)
RAG QA: Ran 41 tests in 0.744s; OK
Bug triage: Ran 34 tests in 0.669s; OK
Test case generator: 7 passed in 0.35s
```

The Android deselections are intentional: the workflow runs host contracts and device scenarios separately. The negative AI regression gates intentionally reject deliberately flawed fixtures while the enclosing deterministic test workflow succeeds. Separately, the executed live A/B quality experiment had a failed strict gate for both profiles. That is the measured quality result, not an infrastructure or schema failure; see the [live report](../weekly-projects/ai-support-eval/LIVE_MODEL_REPORT.md).

## Start with the checkout defect

A duplicate cart request asked for 9 units despite stock of 8. The original demo returned 201 and failed to reserve inventory. The corrected regression verifies both API failure/success and persisted SQL state; a successful order and competing orders cannot consume stock more than once in this single-instance test. The linked [case study](../weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) includes steps, expected vs actual results, acceptance criteria, risk matrix and the historical baseline commit. For a second example focused on fintech, see the [payment callback-to-database case study](../weekly-projects/payment-reconciliation-lab/QA_CASE_STUDY.md).
