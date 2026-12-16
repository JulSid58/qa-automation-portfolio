import os

import requests

BASE_URL = os.getenv("API_BASE_URL", "https://jsonplaceholder.typicode.com")


def test_get_post_returns_expected_fields():
    response = requests.get(f"{BASE_URL}/posts/1", timeout=15)

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == 1
    assert isinstance(body["title"], str)
    assert isinstance(body["body"], str)
    assert isinstance(body["userId"], int)


def test_create_post_returns_created_resource():
    payload = {
        "title": "pytest API practice",
        "body": "A sample request created for a portfolio example.",
        "userId": 1,
    }

    response = requests.post(f"{BASE_URL}/posts", json=payload, timeout=15)

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == payload["title"]
    assert body["body"] == payload["body"]
    assert body["userId"] == payload["userId"]
    assert "id" in body
