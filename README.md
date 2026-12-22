# QA Automation Portfolio

A collection of practical QA work across API testing, browser automation, Python testing, Postman, and test documentation.

## Projects

### Weekly projects

- [Selenium Product Search UI Tests](weekly-projects/selenium-product-search/) - Python + Selenium + pytest UI automation using Page Object Model and explicit waits to search for a product.
- [Product and Orders API Test Suite](weekly-projects/python-product-orders-api/) - a local Python + pytest API project covering product catalog, order creation, totals, stock validation, and negative cases.

### Playwright API and UI checks

JavaScript tests written with Playwright Test. The suite covers authentication, fast route, plans, servers, subscriptions, a tariff currency UI check, negative cases, and input-validation/security-oriented cases.

### Python API testing

A small independent pytest example using the public JSONPlaceholder demo API. It is original practice code created for this portfolio and is not copied from the instructor-led `aqa_tests_starter` repository.

### Postman API collections

- GnuVPN API collection with 39 top-level requests/items.
- GoRest API collection with a small public API workflow.

## Tech stack

- JavaScript, Node.js, Playwright Test
- Python, pytest, Selenium, requests, FastAPI, HTTPX
- Postman and JavaScript test scripts
- API testing, negative testing, Git and GitHub

## Repository layout

- `weekly-projects/` - standalone, scoped weekly QA projects, including Selenium UI automation
- `playwright/` - Playwright tests, helpers, environment configuration
- `python/` - independent pytest API example
- `postman/` - Postman collections and usage notes
- `test-documentation/` - coverage notes and migration decisions

## Run Playwright

```bash
cd playwright
npm install
cp .env.example .env
npx playwright install
npm test
```

Fill the local `.env` file with base URLs and credentials for a dedicated authorized test account. The file is ignored by Git.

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

## Run Postman collections

Import a JSON collection from `postman/collections/` and configure its variables in a local Postman environment before sending requests.

## Verification status

The weekly Product and Orders API project is designed to run locally and uses an in-process mock API. Existing portfolio projects have their own setup instructions; their tests are not run as part of the weekly project.
