# Playwright E-commerce UI Tests

End-to-end UI automation for the public demo store [SauceDemo](https://www.saucedemo.com/).

## Test coverage

### Authentication
- Successful login with valid credentials
- Locked-out user receives an error
- Login is rejected when the password is incorrect

### Shopping cart
- Add a product to the cart
- Remove a product from the cart

### Checkout
- Complete an order with valid customer information
- Checkout validation when the first name is missing

## Project structure

```text
.
├── pages/
│   ├── checkout.page.js
│   ├── inventory.page.js
│   └── login.page.js
├── tests/
│   ├── auth.spec.js
│   ├── cart.spec.js
│   └── checkout.spec.js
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
npm install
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

GitHub Actions runs the UI suite when files in this project or its workflow change, and on pull requests that modify the project. The workflow installs Chromium, executes the tests, and uploads the HTML report as an artifact. Failure screenshots, videos, and traces are retained by Playwright's test configuration.

The workflow can also be started manually from the Actions tab using **Playwright E-commerce UI**.
