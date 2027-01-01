# Payment Reconciliation QA Lab

A self-contained, synthetic payment callback API that demonstrates **API testing + database reconciliation** using Python, pytest, signed payloads and SQLite. It covers failure modes relevant to fintech and subscription products; no live payment provider, customer data, proprietary implementation or secrets are used.

## Reviewer path (60 seconds)

- Read [QA_CASE_STUDY.md](QA_CASE_STUDY.md) for the acceptance criteria, risks and regression coverage.
- Inspect [test_payment_api.py](test_payment_api.py): every test sends an actual HTTP request to a loopback service, and critical checks independently verify persisted invoice, subscription and callback data.
- See [Payment reconciliation CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/payment-reconciliation-lab.yml) for the actual runner results and downloadable JUnit artifact.

## Run locally

Python 3.11+; the API uses only the Python standard library.

```bash
cd weekly-projects/payment-reconciliation-lab
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q --junitxml=reports/payment-results.xml
```

The same suite also supports a no-dependency local check using `python -m unittest -v`. Each test starts its own disposable SQLite database and HTTP server; the concurrency case uses four concurrent HTTP requests. No network calls leave the local process group.

To explore manually, start the local demo with a disposable signing key:

```bash
PAYMENT_LAB_SIGNING_SECRET=demo-only python app.py
```

It binds only to loopback at port 8080. Set `PAYMENT_LAB_DB` to choose a disposable SQLite file; the default `payment-lab.sqlite` is ignored by this project's gitignore.

## API contract (synthetic provider)

| Endpoint | Purpose |
| --- | --- |
| POST /invoices | Create a pending invoice and inactive subscription; fields `invoice_id`, `amount` (decimal string), `currency`. |
| GET /invoices/{invoice_id} | Read persisted invoice/subscription state. |
| POST /callbacks | Apply signed event: `event_id`, `invoice_id`, `sequence`, `amount`, `currency`, `state` (paid/failed/reversed). |

Callbacks use an HMAC SHA-256 hex signature over the exact raw body in the `X-Demo-Signature` header. The signature format is for this lab only, not a provider standard. Amounts are persisted as integer minor units with exact Decimal parsing; invoice creation rounds half-up to the currency's scale (USD/EUR 2, JPY 0, KWD 3). Callback amounts must match both invoice currency and amount without fractional minor units.

The event ID and sequence are unique. An identical signed retry is idempotent, changed-body ID reuse is a conflict, and older sequences are recorded as late without changing state. A failed payment is inactive; a later paid event can activate it. Reversal is terminal and deactivates a previously paid subscription. Invoice update, subscription effect and callback audit entry are one transaction.

**Scope:** this is an intentionally small QA fixture, not a production payment system. No authentication for invoice management, no external provider, no fraud/chargeback accounting, no real-world key rotation or replay-window policy, no distributed delivery guarantee. Production provider specifications and infrastructure must be validated separately.
