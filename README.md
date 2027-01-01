# Julia Sidorova | QA Engineering Portfolio

Practical projects that demonstrate a progression from risk-based manual testing and API investigation to repeatable automation, CI and AI product quality. Everything here is a portfolio exercise or sanitized example; it does not represent a production system.

## 60-second review

- **QA thinking:** [Checkout defect case study](weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) — requesting 9 units with only 8 in stock returned HTTP 201 in the original demo. The regression now checks the API response, persisted order, inventory and SQL together.
- **Payments:** [Payment reconciliation case study](weekly-projects/payment-reconciliation-lab/QA_CASE_STUDY.md) — duplicate and late callback handling, exact currency/money checks, subscription state, and rollback verified via independent SQL.
- **Automation:** [UI tests](weekly-projects/playwright-ecommerce-ui/), [API + database tests](weekly-projects/python-product-orders-api/tests/) and [Android Appium lab](weekly-projects/mobile-qa-appium/). All run in CI; Android device coverage is separate from host-only tests.
- **AI quality:** [Live local-model A/B evaluation](weekly-projects/ai-support-eval/LIVE_MODEL_REPORT.md) — 72 actual Ollama inference calls across 18 scenarios, two repetitions and two profiles. The intent-aware profile passed 2/36 vs 0/36 for strict-v1; both failed the release gate. See [deterministic fixture evidence](weekly-projects/ai-support-eval/EVALUATION_REPORT.md) and [bug triage evaluation](weekly-projects/ai-bug-triage/EVALUATION_REPORT.md) separately.
- **Evidence:** [Dated verification snapshot](docs/REVIEWER_EVIDENCE.md) — test counts, original CI runs and short result excerpts, readable without downloading temporary artifacts.

## Featured projects

| Project | Why it matters | Stack and evidence |
| --- | --- | --- |
| [Checkout quality case study](weekly-projects/python-product-orders-api/) | Investigate a real defect in a fictional API, turn it into a regression, verify transactional inventory and reconcile API results with SQL. [Test plan + bug report](weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) | Python, pytest, FastAPI, SQLite · [![API CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml) |
| [Payment reconciliation QA lab](weekly-projects/payment-reconciliation-lab/) | Verify duplicate/out-of-order callbacks, idempotent activation, failure/reversal, exact amounts and database rollback in a synthetic API. [Case study](weekly-projects/payment-reconciliation-lab/QA_CASE_STUDY.md) | Python, pytest, SQLite · [![Payment CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/payment-reconciliation-lab.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/payment-reconciliation-lab.yml) |
| [E-commerce UI automation](weekly-projects/playwright-ecommerce-ui/) | Browser-based authentication, cart and checkout scenarios; Page Objects, positive/negative coverage and diagnostic reports. | JavaScript, Playwright · [![UI CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml) |
| [Android mobile QA automation lab](weekly-projects/mobile-qa-appium/) | Native demo app, 8 real emulator UI scenarios plus 8 host contract tests; checkout validation and diagnostic artifacts. [Verified Android run](https://github.com/JulSid58/qa-automation-portfolio/actions/runs/52912526792) | Python, pytest, Appium, UiAutomator2 · [![Mobile CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/mobile-qa-appium.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/mobile-qa-appium.yml) |
| [LLM & RAG QA lab](weekly-projects/ai-support-eval/) | Evaluate retrieval, citations, answer quality, privacy and prompt injection across 18 scenarios. 41 offline tests and 72 local-model inference calls with two prompt profiles; both failed the strict quality gate. [Live A/B report](weekly-projects/ai-support-eval/LIVE_MODEL_REPORT.md) · [Fixture report](weekly-projects/ai-support-eval/EVALUATION_REPORT.md) | Python, unittest, JSON, Ollama (optional) · [![AI evaluation CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml) |
| [AI bug triage assistant](weekly-projects/ai-bug-triage/) | Validate bug reports, suggest severity with evidence and detect likely duplicates; 17 labeled cases and a regression gate. [Verified report](weekly-projects/ai-bug-triage/EVALUATION_REPORT.md) | Python, unittest, JSON, Ollama (optional) · [![Triage CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-bug-triage.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-bug-triage.yml) |
| [AI-assisted test case generation](weekly-projects/ai-test-case-generator/) | Generate structured test cases from requirements, validate model responses and test the integration with a mocked client. | Python, pytest, OpenAI API · [![Generator CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-test-case-generator.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-test-case-generator.yml) |

## Reviewer quick start

The checkout, payment reconciliation, AI evaluation, and bug triage suites are self-contained. The Android project includes its own demo app; host tests run without an emulator. The generator unit tests mock the model, so a key is only required for a live generation run. The e-commerce UI suite uses a public demo site.

Clone the repository and run these commands **from its root** (each block is independent).

**Checkout: API + SQL verification**

```bash
cd weekly-projects/python-product-orders-api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
```

**Payment callbacks + SQL verification**

```bash
cd weekly-projects/payment-reconciliation-lab
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

**Playwright e-commerce UI**

```bash
cd weekly-projects/playwright-ecommerce-ui
npm ci
npx playwright install chromium
npm test
```

**Native Android automation (host contract checks)**

```bash
cd weekly-projects/mobile-qa-appium
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -m "not mobile" -v
```

For actual Appium device tests, follow the [Android setup guide](weekly-projects/mobile-qa-appium/README.md).

**AI bug triage (offline evaluation)**

```bash
cd weekly-projects/ai-bug-triage
python triage.py fixtures/sample_report.json
python -m unittest discover -s tests -v
python evaluate.py --output reports/baseline.json
```

**AI regression evaluation**

```bash
cd weekly-projects/ai-support-eval
python -m unittest discover -s tests -v
python rag_lab.py --repeats 3 --output reports/rag-baseline.json
```

**AI test case generator (mocked API)**

```bash
cd weekly-projects/ai-test-case-generator
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
python -m pytest
```

For Windows PowerShell use `.venv\Scripts\Activate.ps1`. More setup details, assumptions and known limitations are in each project's README.

## QA skills mapped to evidence

| Capability | Where to review |
| --- | --- |
| Risk assessment, reproducible bug reports and traceability | [Checkout case study](weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) |
| API contracts, negative scenarios and database reconciliation | [Checkout API tests](weekly-projects/python-product-orders-api/tests/) |
| Payment state, idempotency, currency and rollback | [Payment case study](weekly-projects/payment-reconciliation-lab/QA_CASE_STUDY.md) |
| Browser automation, Page Object Model and debugging artifacts | [Playwright e-commerce](weekly-projects/playwright-ecommerce-ui/) |
| Native Android testing, UiAutomator2 and mobile failure diagnostics | [Mobile QA lab](weekly-projects/mobile-qa-appium/) |
| Structured bug reports, explainable severity and duplicate detection | [AI bug triage](weekly-projects/ai-bug-triage/) |
| AI test design, deterministic regression and response validation | [AI evaluation](weekly-projects/ai-support-eval/) and [test case generator](weekly-projects/ai-test-case-generator/) |
| CI/CD and test evidence | [GitHub Actions](https://github.com/JulSid58/qa-automation-portfolio/actions): workflow status, logs and uploaded artifacts where configured |

## Additional exercises and examples

These remain available for reference but are not the primary projects.

- [Selenium + pytest product search](weekly-projects/selenium-product-search/) - Page Objects, explicit waits and UI assertions.
- [Playwright API and UI examples](playwright/) - environment-configured authenticated API and UI checks; run only against approved test environments.
- [Python API practice](python/) - JSONPlaceholder example.
- [Python fundamentals](python-practice/) - learning exercises.
- [Postman collections](postman/) - example request workflows and validations.
- [Test documentation](test-documentation/) - earlier coverage and migration notes.

## Collaborative learning

My instructor-led project contributions are separate from this independent portfolio. For concrete examples of my merged work in API testing, Pydantic, Playwright and algorithms, see [the collaborative QA practice section of my profile](https://github.com/JulSid58#collaborative-qa-practice).

## Verification and responsible testing

The badges reflect the current GitHub Actions workflow results; use the linked runs to inspect logs and reports. The portfolio distinguishes local deterministic tests, public demo-site tests and checks that depend on an authorized test environment. The LLM/RAG lab runs deterministic synthetic response fixtures by default. Its separate [local-model A/B report](weekly-projects/ai-support-eval/LIVE_MODEL_REPORT.md) records an executed Ollama Qwen2.5 1.5B evaluation and the strict gate failures; results describe this particular model, scenario set, prompt configuration and environment, not general model accuracy. The bug triage metrics also use synthetic labeled data; its local LLM adapter is optional. Never commit credentials, private customer data or production configuration.
