# Playwright API Testing

## Setup

```bash
npm install
cp .env.example .env
npx playwright install
```

Enter authorized environment URLs and credentials in `.env`. Do not commit that file.

## Run

```bash
npm test
npx playwright test --project=chromium
npx playwright show-report
```

The suite includes API checks and one tariff currency UI check. Registration requires a dedicated test identity and is skipped unless the relevant variables are configured. High-volume registration tests from the original source were left out of the default portfolio suite.

## Test coverage

See `TESTCASES.md` and the spec files under `tests/`.
