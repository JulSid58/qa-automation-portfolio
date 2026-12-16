# QA Automation Portfolio

A collection of hands-on QA work focused on API testing, test automation, and test documentation.

## Projects

### Playwright API Automation
JavaScript tests written with Playwright Test. The suite covers authentication, subscriptions, servers, currency, and fast-route endpoints, including negative and security-oriented scenarios.

### Postman API Testing
Postman collections for the GnuVPN API and the public GoRest API. Import the collections into Postman and configure your own environment variables and credentials before running requests.

## Tech Stack
- JavaScript, Node.js
- Playwright Test
- Postman and JavaScript test scripts
- API testing, positive and negative scenarios

## Repository Layout
- `playwright/` - Playwright API automation project
- `postman/` - Postman collections and usage notes
- `test-documentation/` - concise test coverage overview

## Running Playwright Tests

```bash
cd playwright
npm install
npx playwright test
```

Choose the target environment with `TEST_ENV=test|stage|prod`. Login credentials must be supplied through `TEST_EMAIL` and `TEST_PASSWORD`. Do not commit credentials or personal tokens.

## Postman
Import a collection from `postman/collections/`. Set required variables in a local Postman environment. Never commit real access tokens, passwords, or private account data.

## Notes
This repository presents independent QA automation and API testing practice. Test execution results should be added only after tests have been run against an available environment.
