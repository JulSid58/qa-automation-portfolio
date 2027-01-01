# QA case study: from callback to persisted business state

## Problem

A payment endpoint can respond with HTTP success while a duplicate, late or incorrectly parsed event changes business state incorrectly. An API response alone doesn't demonstrate correctness. This lab designs executable checks around observable persistence rather than assuming a 200 means a subscription was activated correctly.

Everything below is synthetic and deliberately isolated from commercial systems.

## Acceptance criteria

1. A valid paid event with the expected amount/currency activates exactly one subscription and persists one applied event.
2. The same signed delivery may be retried (including concurrent requests) without duplicating activation or the audit row. Reusing an event ID with different bytes or an invoice sequence with a different event ID returns a conflict.
3. The newest sequence determines state. Older valid events are retained as late and do not change it; a reversal is terminal and must not be reopened by a stale or newer paid event.
4. A failed event does not activate the subscription; a payment retry may activate it once. A reversal of a paid invoice deactivates it.
5. Accepted amounts equal the original invoice in integer minor units and have the same currency. Locale-formatted, floating-point, overprecise, wrong-currency and mismatched values must not change the database.
6. Authentication failures, invalid states, sequence values and unknown invoices have no business effects.
7. Injected database failure during audit persistence rolls back invoice and subscription writes together. There must be no false success or partially committed business state.

## Risk-based coverage

| Risk | Priority | Example check | Evidence |
| --- | --- | --- | --- |
| Duplicate charge notification reactivates access | P0 | Same event retry and concurrent duplicate requests | HTTP outcomes + one audit row + activation count |
| Reversal races with a stale payment | P0 | Reversed sequence 2 arrives before paid sequence 1 | Latest state stays reversed; older audit row marked late |
| Duplicate identity used with different data | P0 | Same event ID with modified body / same sequence with another ID | 409 + unchanged SQL records |
| Under-/over-payment or currency mismatch | P0 | Reject 19.98 / 20.00 / 1999.00 for 19.99 USD; EUR mismatch | 422 + invoice pending, subscription inactive, no event |
| Amount parsing and precision defect | P0 | Locale separators, numeric JSON, excess precision, half-up and 0/3-decimal currencies | Exact integer minor units in independent SQL queries |
| Failed/reversed payment grants access | P0 | Failed then paid, paid then reversed, invalid later failure | Subscription status and activation count |
| Unauthenticated or tampered callback | P0 | Missing, invalid or changed-body HMAC | 401 + no database writes |
| False success / partial database write | P0 | Inject SQLite audit insert error after business updates | 500 + full rollback independently verified |
| Invalid or unknown event | P1 | Unknown invoice, invalid state and sequence, unsupported currency | 404/422 + no orphan or state mutation |

## Execution and scope

Tests run actual HTTP on a loopback server, then query SQLite through a separate connection. Each fixture starts from fresh data. Concurrent duplicate delivery and forced transactional failure are deterministic regression scenarios, not production load results. See the [workflow](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/payment-reconciliation-lab.yml) for executed test results and JUnit evidence.

Out of scope: real provider integration, reconciliation with settlement/bank statements, partial refunds, multiple subscriptions per invoice, and load testing across distributed infrastructure. A production release would add the provider-specific signature/replay contract, end-to-end settlement reconciliation, recovery/retry tests, and real database isolation/concurrency tests.
