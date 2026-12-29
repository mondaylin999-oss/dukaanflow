from tests.conftest import auth_header


def test_product_creation(client, shop):
    headers = auth_header(client, "shop@example.com")
    response = client.post(
        "/api/products",
        headers=headers,
        json={
            "name": "Sugar",
            "unit": "kg",
            "stock_quantity": "12",
            "min_stock": "4",
            "purchase_price": "38",
            "selling_price": "46",
        },
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Sugar"
    assert response.json()["selling_price_paise"] == 4600


def test_order_creation_and_confirmation_deducts_inventory(client, shop):
    headers = auth_header(client, "shop@example.com")
    created = client.post(
        "/api/orders",
        headers=headers,
        json={
            "customer_id": shop["customer"].id,
            "delivery_date": "2026-12-30",
            "items": [
                {"product_id": shop["rice"].id, "quantity": "20", "unit": "kg"},
                {"product_id": shop["onions"].id, "quantity": "10", "unit": "kg"},
            ],
        },
    )
    assert created.status_code == 200
    order_id = created.json()["id"]
    assert created.json()["status"] == "pending_confirmation"
    assert created.json()["inventory_deducted"] is False

    confirmed = client.post(f"/api/orders/{order_id}/confirm", headers=headers)
    assert confirmed.status_code == 200
    assert confirmed.json()["status"] == "confirmed"
    assert confirmed.json()["inventory_deducted"] is True
    assert confirmed.json()["total_paise"] == 20 * 6000 + 10 * 3000

    rice = client.get(f"/api/products/{shop['rice'].id}", headers=headers)
    assert rice.json()["stock_quantity"] == "80.000" or float(rice.json()["stock_quantity"]) == 80


def test_insufficient_inventory_blocks_confirmation(client, shop):
    headers = auth_header(client, "shop@example.com")
    created = client.post(
        "/api/orders",
        headers=headers,
        json={
            "customer_id": shop["customer"].id,
            "items": [{"product_id": shop["rice"].id, "quantity": "120", "unit": "kg"}],
        },
    )
    order_id = created.json()["id"]
    confirmed = client.post(f"/api/orders/{order_id}/confirm", headers=headers)
    assert confirmed.status_code == 409
    rice = client.get(f"/api/products/{shop['rice'].id}", headers=headers)
    assert float(rice.json()["stock_quantity"]) == 100


def test_duplicate_confirmation_is_rejected(client, shop):
    headers = auth_header(client, "shop@example.com")
    created = client.post(
        "/api/orders",
        headers=headers,
        json={
            "customer_id": shop["customer"].id,
            "items": [{"product_id": shop["rice"].id, "quantity": "5", "unit": "kg"}],
        },
    )
    order_id = created.json()["id"]
    first = client.post(f"/api/orders/{order_id}/confirm", headers=headers)
    assert first.status_code == 200
    second = client.post(f"/api/orders/{order_id}/confirm", headers=headers)
    assert second.status_code == 409
    rice = client.get(f"/api/products/{shop['rice'].id}", headers=headers)
    assert float(rice.json()["stock_quantity"]) == 95


def test_payment_and_outstanding_balance(client, shop):
    headers = auth_header(client, "shop@example.com")
    created = client.post(
        "/api/orders",
        headers=headers,
        json={
            "customer_id": shop["customer"].id,
            "items": [{"product_id": shop["rice"].id, "quantity": "10", "unit": "kg"}],
        },
    )
    client.post(f"/api/orders/{created.json()['id']}/confirm", headers=headers)
    payment = client.post(
        "/api/payments",
        headers=headers,
        json={"customer_id": shop["customer"].id, "amount": "200", "method": "cash"},
    )
    assert payment.status_code == 200
    assert payment.json()["amount_paise"] == 20000
    balance = client.get(f"/api/customers/{shop['customer'].id}/balance", headers=headers)
    assert balance.status_code == 200
    assert balance.json()["total_purchases_paise"] == 60000
    assert balance.json()["total_payments_paise"] == 20000
    assert balance.json()["outstanding_paise"] == 40000
