# Checkout quality case study

**Context:** A fictional online shop with a product catalog and order API. No real company systems or customer data are used.

## Scope and release risk

The checkout API is responsible for validating cart items, preserving inventory and storing an internally consistent order. Overselling, incorrect totals or partial writes have high business impact, even when individual API calls return successful status codes.

### Acceptance criteria

- R1. Unknown products return 404; invalid request shapes or quantities outside 1–10 per line return 422.
- R2. When the sum of requested quantities for a product exceeds available stock, checkout returns 409. Duplicate lines are aggregated before inventory validation.
- R3. A successful checkout returns 201, creates exactly one retrievable order, and reserves inventory once.
- R4. If any item is invalid or unavailable, no order, item or stock change is committed.
- R5. Order totals match line totals and stored prices exactly to cents.
- R6. Competing orders must not oversell inventory in this local single-app test.

## Risk-based test matrix

| ID | Risk / requirement | Scenario | Expected result | Evidence |
| --- | --- | --- | --- | --- |
| QA-01 | High / R2 | Two cart lines for product 1: quantities 5 and 4; stock 8 | 409; stock unchanged; no order | [Duplicate lines](tests/test_inventory.py) |
| QA-02 | High / R3 | Order all 8 units, then request one more | 201 then 409; stock 0 | [Stock decrement](tests/test_inventory.py) |
| QA-03 | High / R4 | Valid item plus out-of-stock or unknown item | 409 or 404; no partial DB write | [Atomic rollback](tests/test_inventory.py) |
| QA-04 | High / R5 | Two items priced in cents; inspect order and database | API totals, SQL totals and stock agree | [SQL reconciliation](tests/test_inventory.py) |
| QA-05 | High / R6 | Two concurrent orders for 5 units with stock 8 | One 201 and one 409; stock 3 | [Competing orders](tests/test_inventory.py) |
| QA-06 | Medium / R2, R3 | Valid duplicate lines: 2 and 3 units | One combined line; stock 3 | [Aggregation](tests/test_inventory.py) |
| QA-07 | Medium / R1, R5 | Quantity 0, 11, missing cart; fractional dollar price | 422 or exact 2-decimal total | [Contract](tests/test_orders_api.py), [precision](tests/test_inventory.py) |
| QA-08 | Medium / R1, R3 | Known catalog, unknown product/order, normal checkout | 200 / 404 / 201 as appropriate | [Products](tests/test_products_api.py), [orders](tests/test_orders_api.py) |

## Defect report: QA-01 — Duplicate cart lines allow overselling

**Severity:** High (inventory integrity). **Priority:** P1 for the fictional release.

**Affected baseline:** [Original demo API at commit 38e0517](https://github.com/JulSid58/qa-automation-portfolio/blob/38e051742ed635a3a5a509a30672c662afe9bc4e/weekly-projects/python-product-orders-api/app/main.py).

**Preconditions:** Fresh app instance; product 1 (Wireless Mouse) has 8 units in stock.

**Steps:**

1. GET /products/1 and confirm stock = 8.
2. POST /orders using the following body:

```json
{"items": [{"product_id": 1, "quantity": 5}, {"product_id": 1, "quantity": 4}]}
```

3. Inspect the HTTP status, then GET /products/1 and GET /orders/1.

**Expected:** 409 Conflict, stock still 8, order not found (404).

**Observed on the original demo:** HTTP 201 despite requesting 9 units with only 8 available. A separate full-stock purchase also returned 201 and inventory remained at 8.

**Technical cause:** Inventory was checked separately per cart line and was never reserved when a successful order was stored.

**Fix in the current demo:** Aggregate quantities by product, validate all items, and persist order, lines and inventory changes in one SQLite transaction. Persist monetary values in integer cents.

### Regression evidence

| Check | Original implementation (executed) | Updated regression expected |
| --- | --- | --- |
| Duplicate cart lines, 5 + 4 | 201 (incorrect) | 409, no order, stock unchanged |
| Checkout 8 then read stock | 201; stock remains 8 (incorrect) | 201; stock 0; subsequent order 409 |

Re-run the tests rather than relying on the table:

```bash
python -m pytest tests/test_inventory.py -v
```

The [CI workflow](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml) executes the complete suite and publishes JUnit XML.

### Independent SQL evidence

The regression suite checks API and SQL results through separate paths. For an order consisting of two mice and one laptop stand, stored line totals should be 4998 and 3100 cents; the persisted and returned order totals should both equal 8098 cents.

```sql
SELECT o.total_cents, SUM(i.line_total_cents) AS calculated_cents
FROM orders AS o
JOIN order_items AS i ON i.order_id = o.id
WHERE o.id = ?
GROUP BY o.id;
```

The test also checks remaining stock and that failed orders do not appear in either order table.

## Exit criteria and limitations

Before accepting changes to this demo, the full API suite and P1 inventory regressions must pass. The suite checks one app instance, not a real distributed checkout or payment service. Production concerns such as authenticating customers, payments, expiry of reservations, refunds, large-volume concurrency and recovery from infrastructure failures are not covered.
