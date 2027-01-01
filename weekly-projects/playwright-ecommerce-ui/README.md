# Playwright E-commerce UI Tests

End-to-end UI automation for the public demo store [SauceDemo](https://www.saucedemo.com/).

## Test coverage

Ten independent Chromium tests exercise authentication, cart state and checkout. Each test starts with a fresh browser context and uses public SauceDemo demo credentials.

See [QA coverage matrix](QA-COVERAGE.md) for priorities, risks, automated evidence and manual follow-up tests.


### Authentication
- Successful login with valid credentials
- Locked-out user receives an error
- Login is rejected when the password is incorrect

### Shopping cart
- Add a product to the cart
- Remove a product from the cart and verify the resulting empty state
- Two named products persist after reload; removing one leaves the other and updates the badge

### Checkout
- Complete a two-item order, reconcile displayed subtotal and total using integer cents, and verify the cart badge resets
- Parameterized missing first name, last name and postal code validation; correct the invalid data and continue

## Project structure

```text
.
├── pages/
│   ├── cart.page.js
│   ├── checkout.page.js
│   ├── inventory.page.js
│   └── login.page.js
├── tests/
│   ├── auth.spec.js
│   ├── cart.spec.js
│   └── checkout.spec.js
├── QA-COVERAGE.md
├── playwright.config.js
└── package.json
```

## Tech stack

- JavaScript (ES modules)
- Playwright Test
- Page Object Model
- Chromium
- GitHub Actions

## Run locally

From this directory:

```bash
npm ci
npx playwright install chromium
npm test
```

Run only Chromium tests:

```bash
npm run test:chromium
```

Run tests with the browser visible:

```bash
npm run test:headed
```

Open the HTML report after a test run:

```bash
npm run report
```

## Continuous integration

[![Playwright E-commerce UI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/playwright-ecommerce-ui.yml)


GitHub Actions runs the UI suite when files in this project or its workflow change, and on pull requests that modify the project. The workflow installs dependencies from the committed lockfile with `npm ci`, installs Chromium, executes the tests, and uploads the HTML report as an artifact. See the [dated evidence snapshot](../../docs/REVIEWER_EVIDENCE.md) for a permanent summary of an executed run. Failure screenshots, videos, and traces are retained by Playwright's test configuration.

The workflow can also be started manually from the Actions tab using **Playwright E-commerce UI**.
