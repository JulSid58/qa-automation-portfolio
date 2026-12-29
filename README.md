# QA Automation Portfolio

Practical QA projects by Julia Sidorova, covering API testing, browser automation, negative scenarios and test documentation.

## Start here

| Project | What it demonstrates | Stack |
| --- | --- | --- |
| [AI Support Assistant Evaluation](weekly-projects/ai-support-eval/) | Structured response checks, grounded citations, uncertainty, privacy and regression detection with synthetic LLM fixtures | Python, unittest, JSON, GitHub Actions |
| [Product and Orders API Test Suite](weekly-projects/python-product-orders-api/) | Local demo API, positive and negative tests, isolated test data, order totals and stock validation | Python, pytest, FastAPI, HTTPX |
| [Selenium Product Search UI Tests](weekly-projects/selenium-product-search/) | Page Object Model, explicit waits, product search and UI assertions | Python, Selenium, pytest |
| [Playwright tests](playwright/) | Authentication, subscription and plan workflows, API validation and UI checks | JavaScript, Playwright |
| [Python API testing](python/) | Independent API practice using JSONPlaceholder | Python, pytest, requests |
| [Postman collections](postman/) | API workflows, environment variables and request validation | Postman, JavaScript |
| [Test documentation](test-documentation/) | Coverage notes and testing decisions | QA documentation |

## Run the self-contained API project

This project uses an in-memory demo shop. It requires no external API, credentials or running web server.

```bash
cd weekly-projects/python-product-orders-api
python -m pip install -r requirements.txt
python -m pytest -v
```

### Continuous integration

The [Product and Orders API tests workflow](.github/workflows/product-orders-api.yml) runs the isolated suite on GitHub Actions and saves a JUnit XML report as an artifact. It does not run live-system tests or require secrets.

## Run the other projects

### Playwright

```bash
cd playwright
npm install
cp .env.example .env
npx playwright install
npm test
```

Configure the local environment using only a dedicated, authorized test system and account. Do not commit credentials or run these checks against production.

To run only Chromium or open the HTML report, use the package scripts:

```bash
npm run test:chromium
npm run report
```

## Run Python tests

```bash
cd python
python -m pip install -r requirements.txt
pytest -v
```

### Postman

Import a collection from [postman/collections](postman/collections/) and configure local variables. The GnuVPN collection contains 39 requests with environment-based configuration; the GoRest collection demonstrates a public API workflow. Use only authorized test data.

## Tech stack

JavaScript, Node.js, Playwright, Python, pytest, Selenium, FastAPI, HTTPX, requests, Postman, Git and GitHub Actions.

## Verification scope

The self-contained Product and Orders API suite and the [AI support evaluation project](weekly-projects/ai-support-eval/) each have dedicated CI workflows. The AI project uses synthetic responses, not a live model. Other projects have separate setup instructions and may need authorized test environments.
