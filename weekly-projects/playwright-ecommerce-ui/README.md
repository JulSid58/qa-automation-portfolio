# Playwright E-commerce UI Tests

A small end-to-end UI automation project for the public demo store [SauceDemo](https://www.saucedemo.com/).

## Coverage

### Authentication
- Successful login with a valid user
- Error shown for a locked-out user
- Login rejected when the password is incorrect

### Shopping cart
- Add a product to the cart
- Remove a product from the cart

## Tech stack

- JavaScript (ES modules)
- Playwright Test
- Page Object Model
- Chromium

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

Screenshots and videos are retained for failed tests; traces are recorded on the first retry.
