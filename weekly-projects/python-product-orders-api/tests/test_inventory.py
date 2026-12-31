from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def shop(tmp_path):
    # A real, disposable SQLite file lets tests independently inspect storage.
    path = tmp_path / "shop.sqlite3"
    with TestClient(create_app(path)) as client:
        yield client, path


def create_order(client, *items):
    return client.post(
        "/orders",
        json={"items": [
            {"product_id": product_id, "quantity": quantity}
            for product_id, quantity in items
        ]},
    )


def test_duplicate_lines_cannot_bypass_stock_limit(shop):
    client, _ = shop
    # Mouse stock is eight; each line alone is legal, but the sum is nine.
    response = create_order(client, (1, 5), (1, 4))
    assert response.status_code == 409
    assert client.get("/products/1").json()["stock"] == 8
    assert client.get("/orders/1").status_code == 404


def test_stock_is_decremented_and_next_checkout_is_rejected(shop):
    client, _ = shop
    assert create_order(client, (1, 8)).status_code == 201
    assert client.get("/products/1").json()["stock"] == 0
    assert create_order(client, (1, 1)).status_code == 409


def test_valid_duplicate_lines_are_aggregated(shop):
    client, _ = shop
    response = create_order(client, (1, 2), (1, 3))
    assert response.status_code == 201
    order = response.json()
    assert len(order["items"]) == 1
    assert order["items"][0]["quantity"] == 5
    assert order["total"] == 124.95
    assert client.get("/products/1").json()["stock"] == 3


@pytest.mark.parametrize("bad_item,expected_status", [
    ((2, 1), 409),
    ((999, 1), 404),
])
def test_invalid_multi_item_checkout_is_atomic(shop, bad_item, expected_status):
    client, path = shop

    response = create_order(client, (1, 2), bad_item)

    assert response.status_code == expected_status
    assert client.get("/products/1").json()["stock"] == 8
    assert client.get("/orders/1").status_code == 404
    with closing(sqlite3.connect(path, uri=True)) as db:
        assert db.execute("SELECT COUNT(*) FROM orders").fetchone() == (0,)
        assert db.execute("SELECT COUNT(*) FROM order_items").fetchone() == (0,)


def test_api_result_reconciles_with_database(shop):
    client, path = shop

    response = create_order(client, (1, 2), (3, 1))

    assert response.status_code == 201
    order = response.json()
    assert client.get(f"/orders/{order['id']}").json() == order

    # Verify storage with independent SQL, not another copy of the API logic.
    with closing(sqlite3.connect(path, uri=True)) as db:
        remaining = db.execute(
            "SELECT id, stock FROM products ORDER BY id"
        ).fetchall()
        assert remaining == [(1, 6), (2, 0), (3, 4)]

        rows = db.execute("""
            SELECT product_id, quantity, unit_price_cents, line_total_cents
            FROM order_items WHERE order_id = ? ORDER BY product_id
        """, (order["id"],)).fetchall()
        assert rows == [(1, 2, 2499, 4998), (3, 1, 3100, 3100)]

        stored = db.execute("""
            SELECT o.total_cents, SUM(i.line_total_cents), o.status
            FROM orders AS o JOIN order_items AS i ON i.order_id = o.id
            WHERE o.id = ? GROUP BY o.id
        """, (order["id"],)).fetchone()
        assert stored == (8098, 8098, "created")
        assert order["total"] == stored[0] / 100


def test_competing_orders_do_not_oversell(shop):
    client, path = shop

    # Two independent requests each need five units; only eight exist.
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: create_order(client, (1, 5)), range(2)))

    assert sorted(r.status_code for r in results) == [201, 409]
    assert client.get("/products/1").json()["stock"] == 3
    with closing(sqlite3.connect(path, uri=True)) as db:
        assert db.execute("SELECT COUNT(*) FROM orders").fetchone() == (1,)


def test_quantity_boundary_and_price_precision(shop):
    client, _ = shop
    response = create_order(client, (1, 3))
    assert response.status_code == 201
    assert response.json()["total"] == 74.97
    assert response.json()["items"][0]["line_total"] == 74.97
