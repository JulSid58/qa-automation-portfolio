# QA Automation Portfolio

A collection of practical QA work across API testing, browser automation, Python testing, Postman, and test documentation.

## Projects

### Playwright API and UI checks
JavaScript tests written with Playwright Test. The suite covers authentication, fast route, plans, servers, subscriptions, a tariff currency UI check, negative cases, and input-validation/security-oriented cases.

### Python API testing
A small independent pytest example using the public JSONPlaceholder demo API. It is original practice code created for this portfolio and is not copied from the instructor-led `aqa_tests_starter` repository.

### Postman API collections
- GnuVPN API collection with 39 top-level requests/items.
- GoRest API collection with a small public API workflow.

## Tech stack

- JavaScript, Node.js, Playwright Test
- Python, pytest, requests
- Postman and JavaScript test scripts
- API testing, negative testing, Git and GitHub

## Repository layout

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

## Run Python tests

```bash
cd python
python -m pip install -r requirements.txt
pytest -v
```

## Run Postman collections

Import a JSON collection from `postman/collections/` and configure its variables in a local Postman environment before sending requests.

## Verification status

The repository structure and source files have been reviewed and sanitized for this migration. Automated tests have not yet been executed from this repository, so no passing test result is claimed. Registration and high-volume scenarios are intentionally excluded from the default Playwright suite to avoid accidental account creation or load on a shared environment.
