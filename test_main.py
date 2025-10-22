import requests
from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


def test_create_order_success(requests_mock):
    requests_mock.get(
        "http://127.0.0.1:5050/api/v1/products/1",
        json={"id": 1, "name": "Laptop", "price": 1200.50}
    )
    requests_mock.get(
        "http://127.0.0.1:5050/api/v1/products/2",
        json={"id": 2, "name": "Smartphone", "price": 800.00}
    )

    order_payload = [
        {"product_id": 1, "quantity": 1},
        {"product_id": 2, "quantity": 2}
    ]

    response = client.post("/orders", json=order_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["items"][0]["product_id"] == 1
    assert data["items"][1]["product_id"] == 2
    assert data["total_amount"] == 2800.50


def test_create_order_product_not_found(requests_mock):
    requests_mock.get("http://127.0.0.1:5050/api/v1/products/99", status_code=404)
    payload = [{"product_id": 99, "quantity": 1}]
    response = client.post("/orders", json=payload)
    assert response.status_code == 400
    assert "Product with id 99 not found" in response.json()["detail"]


def test_create_order_product_service_unavailable(requests_mock):
    requests_mock.get(
        "http://127.0.0.1:5050/api/v1/products/1",
        exc=requests.exceptions.ConnectionError
    )
    payload = [{"product_id": 1, "quantity": 1}]
    response = client.post("/orders", json=payload)
    assert response.status_code == 503
    assert "Cannot connect to Product service" in response.json()["detail"]
