import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture
def client():
    return TestClient(create_app())


def test_customer_can_create_order_and_retrieve_it(client):
    payload = {"items": [{"product_id": 1, "quantity": 2}, {"product_id": 3, "quantity": 1}]}

    response = client.post("/orders", json=payload)

    assert response.status_code == 201
    order = response.json()
    assert order["id"] == 1
    assert order["status"] == "created"
    assert order["total"] == 80.98
    assert client.get("/orders/1").json() == order


def test_order_rejects_product_with_insufficient_stock(client):
    response = client.post("/orders", json={"items": [{"product_id": 2, "quantity": 1}]})

    assert response.status_code == 409
    assert "Insufficient stock" in response.json()["detail"]


def test_order_rejects_unknown_product(client):
    response = client.post("/orders", json={"items": [{"product_id": 404, "quantity": 1}]})

    assert response.status_code == 404
    assert response.json()["detail"] == "Product 404 not found"


@pytest.mark.parametrize("payload", [
    {"items": []},
    {"items": [{"product_id": 1, "quantity": 0}]},
    {"items": [{"product_id": 1, "quantity": 11}]},
    {"items": [{"product_id": -1, "quantity": 1}]},
    {},
])
def test_order_rejects_invalid_payloads(client, payload):
    response = client.post("/orders", json=payload)

    assert response.status_code == 422


def test_missing_order_returns_404(client):
    response = client.get("/orders/77")

    assert response.status_code == 404
    assert response.json()["detail"] == "Order not found"
