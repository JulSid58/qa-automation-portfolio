# Test Documentation

## Playwright test coverage

- Sign in and logout
- Fast route positive and authorization/input-negative scenarios
- Plan response and authorization checks
- Servers list and authorization checks
- Subscriptions and authorization checks
- Sign-up validation and selected malformed-input scenarios
- Currency display check for the Russian tariff page

## Migration notes

- The original `logout_negative_api.spec.js` actually contained Fast Route checks, so it was not copied under a misleading logout filename.
- The original `test_gnuvpn.spec.js` was an incomplete Appium/WebdriverIO draft with syntax errors, so it is excluded from the Playwright suite.
- Empty placeholder files and unused configuration files were omitted.
- High-volume registration tests and the original concurrent registration tests were not copied into the default suite. They may create many accounts and should be maintained separately for a controlled test environment.
- Credentials and personal email addresses from the original test fixtures and Postman collection were replaced with safe placeholders. Postman response examples were removed from the shared collection.

## Verification status

Files and configuration have been reviewed during the migration. Tests have not yet been executed from this new repository. Do not mark the suite as passing until it has been run against a configured test environment.
