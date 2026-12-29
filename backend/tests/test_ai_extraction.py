from datetime import date

from app.schemas.ai import ExtractionResult
from app.services.ai.demo_extractor import extract_demo
from tests.conftest import auth_header


def test_demo_extracts_order():
    result = extract_demo("Tomorrow, send 20 kg of rice and 10 kg of onions to Raj.", today=date(2026, 12, 29))
    assert result.intent == "create_order"
    assert result.customer_name == "Raj"
    assert result.delivery_date == date(2026, 12, 30)
    names = {item.product_name: item for item in result.items}
    assert names["Rice"].quantity == 20
    assert names["Rice"].unit == "kg"
    assert names["Onions"].quantity == 10
    assert result.clarification_required is False


def test_demo_extracts_inventory_and_payment():
    inventory = extract_demo("We received 50 new packets of milk today.")
    assert inventory.intent == "update_inventory"
    assert inventory.product_name == "Milk"
    assert inventory.quantity == 50
    assert inventory.unit == "packet"

    payment = extract_demo("Raj paid 2,000 rupees today.")
    assert payment.intent == "record_payment"
    assert payment.customer_name == "Raj"
    assert payment.amount == 2000


def test_ambiguous_unit_requires_clarification():
    result = extract_demo("Send 20 rice to Raj.")
    assert result.intent == "create_order"
    assert result.clarification_required is True
    assert any(field.startswith("unit:") for field in result.missing_fields)


def test_invalid_ai_output_is_rejected():
    try:
        ExtractionResult.model_validate({"intent": "not_a_real_intent", "confidence": 2})
        assert False, "invalid intent should fail"
    except Exception:
        pass


def test_assistant_order_requires_confirmation(client, shop):
    headers = auth_header(client, "shop@example.com")
    response = client.post(
        "/api/ai/message",
        headers=headers,
        json={"text": "Tomorrow, send 20 kg of rice and 10 kg of onions to Raj."},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["provider_mode"] == "demo"
    assert "Demo mode" in body["provider_label"]
    assert body["requires_confirmation"] is True
    assert body["extraction"]["intent"] == "create_order"

    rice_before = client.get(f"/api/products/{shop['rice'].id}", headers=headers)
    assert float(rice_before.json()["stock_quantity"]) == 100

    confirm = client.post(
        "/api/ai/confirm",
        headers=headers,
        json={"conversation_id": body["conversation_id"], "message_id": body["message_id"]},
    )
    assert confirm.status_code == 200
    rice_after = client.get(f"/api/products/{shop['rice'].id}", headers=headers)
    assert float(rice_after.json()["stock_quantity"]) == 80


def test_assistant_does_not_create_ambiguous_order(client, shop):
    headers = auth_header(client, "shop@example.com")
    response = client.post(
        "/api/ai/message",
        headers=headers,
        json={"text": "Send 20 rice to Raj."},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["clarification_required"] is True
    assert body["requires_confirmation"] is False
    orders = client.get("/api/orders", headers=headers)
    assert orders.json() == []
