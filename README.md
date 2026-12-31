# Julia Sidorova | QA Engineering Portfolio

Practical projects that demonstrate a progression from risk-based manual testing and API investigation to repeatable automation, CI and AI product quality. Everything here is a portfolio exercise or sanitized example; it does not represent a production system.

## Featured projects

| Project | Why it matters | Stack and evidence |
| --- | --- | --- |
| [Checkout quality case study](weekly-projects/python-product-orders-api/) | Investigate a real defect in a fictional API, turn it into a regression, verify transactional inventory and reconcile API results with SQL. [Test plan + bug report](weekly-projects/python-product-orders-api/QA_CASE_STUDY.md) | Python, pytest, FastAPI, SQLite · [![API CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml) |
| [E-commerce UI automation](weekly-projects/playwright-ecommerce-ui/) | Browser-based authentication, cart and checkout scenarios; Page Objects, positive/negative coverage and diagnostic reports. | JavaScript, Playwright · [![UI CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml) |
| [LLM & RAG QA lab](weekly-projects/ai-support-eval/) | Evaluate retrieval, citations, answer quality, privacy and prompt injection across 18 scenarios; local Ollama integration and reproducible offline regression gate. [Verified report](weekly-projects/ai-support-eval/EVALUATION_REPORT.md) | Python, unittest, JSON, Ollama (optional) · [![AI evaluation CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-support-eval.yml) |
| [AI-assisted test case generation](weekly-projects/ai-test-case-generator/) | Generate structured test cases from requirements, validate model responses and test the integration with a mocked client. | Python, pytest, OpenAI API · [![Generator CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-test-case-generator.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/ai-test-case-generator.yml) |

## Reviewer quick start

The checkout and AI evaluation suites are self-contained. The generator unit tests mock the model, so a key is only required for a live generation run. The e-commerce UI suite uses a public demo site.

Clone the repository and run these commands **from its root** (each block is independent).

**Checkout: API + SQL verification**

```bash
cd weekly-projects/python-product-orders-api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
```

**Playwright e-commerce UI**

```bash
cd weekly-projects/playwright-ecommerce-ui
npm install
npx playwright install chromium
npm test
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
| Browser automation, Page Object Model and debugging artifacts | [Playwright e-commerce](weekly-projects/playwright-ecommerce-ui/) |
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

The badges reflect the current GitHub Actions workflow results; use the linked runs to inspect logs and reports. The portfolio distinguishes local deterministic tests, public demo-site tests and checks that depend on an authorized test environment. The LLM/RAG lab runs deterministic synthetic response fixtures by default and supports optional local-model evaluation; no live inference accuracy is claimed by the offline report. Never commit credentials, private customer data or production configuration.
