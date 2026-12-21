from fastapi.testclient import TestClient

from app.main import create_app


def test_products_list_returns_catalog_and_total():
    client = TestClient(create_app())

    response = client.get("/products")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 3
    assert [item["id"] for item in body["items"]] == [1, 2, 3]


def test_product_details_returns_expected_product():
    client = TestClient(create_app())

    response = client.get("/products/1")

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Wireless Mouse",
        "price": 24.99,
        "stock": 8,
    }


def test_unknown_product_returns_404():
    client = TestClient(create_app())

    response = client.get("/products/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"
