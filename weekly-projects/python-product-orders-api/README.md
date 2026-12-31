# Product and Orders API | Checkout quality case study

[![API regression CI](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml/badge.svg?branch=main)](https://github.com/JulSid58/qa-automation-portfolio/actions/workflows/product-orders-api.yml)

A self-contained QA automation project for a fictional shop. It tests the API, order lifecycle, inventory, money calculations and database consistency without a live server, credentials or production data.

**Start here:** [Risk-based test plan, defect investigation and regression evidence](QA_CASE_STUDY.md).

## What it demonstrates

- Functional and contract testing with pytest, HTTPX and FastAPI's TestClient.
- Negative and boundary coverage: missing products, empty carts, invalid quantities and out-of-stock items.
- Stateful scenarios: duplicate cart lines, exact-stock checkout, subsequent orders and competing checkouts.
- Independent SQL assertions for stored orders, inventory and exact integer-cent totals.
- Atomic updates: a failed checkout must not leave partial inventory reservations or order rows.
- Isolated test data and CI reporting using JUnit XML.

## Run locally

Use Python 3.10+; CI uses Python 3.12.

```bash
cd weekly-projects/python-product-orders-api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pytest -v
```

On Windows, activate with `.venv\Scripts\activate`.

Run a focused inventory regression or generate a report:

```bash
python -m pytest tests/test_inventory.py -v
python -m pytest --junitxml=reports/junit.xml
```

The suite uses an isolated SQLite database for each app instance. Tests exercise the actual HTTP routes in-process; the SQL checks use their own connection to a disposable database file. No network access is needed after dependency installation.

## Structure

| Path | Purpose |
| --- | --- |
| [app/main.py](app/main.py) | Fictional FastAPI service and transactional SQLite storage |
| [tests/test_products_api.py](tests/test_products_api.py) | Product catalog and lookup tests |
| [tests/test_orders_api.py](tests/test_orders_api.py) | Happy path, response contract and invalid input tests |
| [tests/test_inventory.py](tests/test_inventory.py) | Stock, concurrency, transaction and SQL reconciliation regression |
| [QA_CASE_STUDY.md](QA_CASE_STUDY.md) | Requirements, test design, reproducible defect and evidence |
| [CI workflow](../../.github/workflows/product-orders-api.yml) | Python setup, pytest execution and JUnit artifact |

## Scope

The demo deliberately focuses on checkout consistency rather than pretending to be a full commerce platform. Authentication, payment gateway integration, deployment, load testing and distributed database behavior are outside scope. The concurrency test covers simultaneous requests to one app instance; it is not a throughput benchmark.
