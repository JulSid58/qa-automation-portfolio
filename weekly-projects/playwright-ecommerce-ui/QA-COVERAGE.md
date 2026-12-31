# Risk-based QA coverage: SauceDemo

## Scope and approach

Public demo e-commerce UI, Chromium, standard and locked-out demo accounts. This portfolio suite targets the highest-risk shopping journey: authentication, cart integrity and checkout. It verifies user-visible behavior only. Payment processing, back-end inventory updates and tax rate compliance are outside scope because this demo does not expose those contracts.

- **P0** - A user cannot finish a purchase, gains access incorrectly, or sees an inconsistent order total.
- **P1** - Cart state or form validation is inaccurate.
- **P2** - Secondary presentation or usability issue.

The following test scenarios can run independently in CI; no production data, real accounts or payments are used.

| ID | Risk / priority | Automated scenario | Expected evidence |
| --- | --- | --- | --- |
| AUTH-01 | Valid customer blocked (P0) | Valid credentials | Inventory page and Products heading |
| AUTH-02 | Locked account granted access (P0) | Locked-out credentials | Visible locked-out error |
| AUTH-03 | Incorrect password accepted (P0) | Invalid password | Visible invalid-credentials error |
| CART-01 | Selected item lost (P1) | Add a named product | Badge = 1; exact product name appears in cart |
| CART-02 | Item remains after removal (P1) | Add, remove from inventory, open cart | No badge; Add to cart is restored; cart has zero product names |
| CART-03 | Cart state lost or wrong item removed (P1) | Add two named products; reload cart; remove one | Both products persist after reload; remaining product and badge agree |
| CHK-01 | Incorrect amount or unsuccessful order (P0) | Complete a two-item order | Selected names; subtotal equals sum of line prices; total equals subtotal and tax; order confirmation; badge cleared |
| CHK-02 | Invalid customer information accepted (P1) | Empty first name, then correct it | Field-specific error; cannot advance until corrected |
| CHK-03 | Invalid customer information accepted (P1) | Empty last name, then correct it | Field-specific error; cannot advance until corrected |
| CHK-04 | Invalid customer information accepted (P1) | Empty postal code, then correct it | Field-specific error; cannot advance until corrected |

## Manual follow-up (not automated or asserted as executed)

| ID | Priority | Scenario | What to observe |
| --- | --- | --- | --- |
| MAN-01 | P0 | Direct navigation to inventory and checkout URLs while signed out | Protected pages are not usable without a valid session |
| MAN-02 | P1 | Leave checkout using Cancel; return to inventory/cart | No phantom confirmation; cart contents remain consistent |
| MAN-03 | P1 | Product sort by low/high price | Visible product prices are in the requested order |
| MAN-04 | P2 | Navigate login and checkout using only keyboard, then a narrow viewport | Focus order, visible labels, errors and action buttons remain usable |

## Triage and evidence

If a CI run fails, open its uploaded Playwright HTML report. Inspect the failing step, screenshot, trace and retained video (where captured). Repeat only the affected test locally with:

```bash
npx playwright test tests/checkout.spec.js --project=chromium --grep "consistent item prices"
```

A reproducible issue should include the scenario ID, environment/browser, steps, expected result, actual result and report/trace link. Confirm whether the failure is a product defect, a test problem or demo-environment instability. Do not infer back-end or payment correctness from a passing UI check.
