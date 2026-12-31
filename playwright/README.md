# Playwright API Testing

## Setup

```bash
npm install
cp .env.example .env
npx playwright install
```

Enter authorized test or staging URLs and dedicated test-account credentials in `.env` (choose `TEST_ENV=test` or `TEST_ENV=stage`). Do not commit that file. The legacy configuration has a production option for compatibility; do not configure or select it for these portfolio checks. The public IP-shaped request fixtures are synthetic documentation addresses, not real user IPs. The original service was not contacted during fixture anonymization. If a success scenario requires a routable/geolocatable IP, substitute an approved fixture for your controlled test system before running it; documentation IPs may not produce successful routing responses.

## Run

```bash
npm test
npm run test:chromium
npm run report
```

The suite includes API checks and one tariff currency UI check. Registration requires a dedicated test identity and is skipped unless the relevant variables are configured. High-volume registration tests from the original source were left out of the default portfolio suite.

## Test coverage

See `TESTCASES.md` and the spec files under `tests/`.
