# Product and Orders API Test Suite

A compact, original QA automation project for a fictional online shop. It uses Python, pytest, FastAPI, and HTTPX to verify product catalog and order workflows against a local in-memory API.

## Coverage

- Product catalog returns the expected list and item count.
- Product details return the correct data; unknown products return 404.
- Successful order creation calculates line totals and the order total.
- Orders can be retrieved after creation.
- Insufficient stock returns 409.
- Unknown products and unknown orders return 404.
- Invalid payloads, empty carts, non-positive quantities, and quantities above the limit return 422.

The API is a local mock created by this project. Tests do not create real accounts, contact production systems, or require internet access.

## Requirements

- Python 3.10+
- pip

## Setup

From the repository root:

```bash
cd weekly-projects/python-product-orders-api
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

The environment file contains a local placeholder URL for reference. The automated tests use FastAPI's in-process TestClient, so no server or external URL is required.

## Run tests

```bash
pytest -v
```

Run one test module:

```bash
pytest -v tests/test_orders_api.py
```

## Project structure

```text
app/
  main.py                 # Demo shop API and isolated app factory
tests/
  test_products_api.py    # Product catalog positive and negative checks
  test_orders_api.py      # Order workflow, validation, and error checks
.env.example
pytest.ini
requirements.txt
```

Each test creates an isolated application instance so order state does not leak between tests.
