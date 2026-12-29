from __future__ import annotations

import json
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.money import format_inr
from app.models import AIConversation, AIMessage, Business, Customer, Product, User
from app.schemas.ai import ExtractionResult
from app.schemas.catalog import OrderCreate, OrderItemIn, PaymentCreate
from app.services.ai.provider import get_provider
from app.services.balances import business_outstanding, customer_totals
from app.services.inventory import apply_stock_change
from app.services.orders import confirm_order, create_order, serialize_order
from app.services.payments import record_payment
from app.services.reminders import refresh_reminders


def _match_customer(db: Session, business_id: int, name: str | None) -> Customer | None:
    if not name:
        return None
    return (
        db.query(Customer)
        .filter(Customer.business_id == business_id, Customer.name.ilike(name.strip()))
        .first()
    )


def _match_product(db: Session, business_id: int, name: str | None) -> Product | None:
    if not name:
        return None
    product = (
        db.query(Product)
        .filter(
            Product.business_id == business_id,
            Product.archived.is_(False),
            Product.name.ilike(name.strip()),
        )
        .first()
    )
    if product:
        return product
    return (
        db.query(Product)
        .filter(
            Product.business_id == business_id,
            Product.archived.is_(False),
            Product.name.ilike(f"%{name.strip()}%"),
        )
        .first()
    )


def validate_extraction(db: Session, business_id: int, extraction: ExtractionResult) -> ExtractionResult:
    missing = list(extraction.missing_fields)

    if extraction.intent == "create_order":
        customer = _match_customer(db, business_id, extraction.customer_name)
        if customer:
            extraction.customer_id = customer.id
            extraction.customer_name = customer.name
        elif extraction.customer_name:
            if "customer_name" not in missing:
                missing.append("customer_match")
            extraction.clarification_required = True
            extraction.clarification_question = (
                f"I could not find a customer named {extraction.customer_name}. "
                "Add the customer first or correct the name."
            )
        validated_items = []
        for item in extraction.items:
            product = _match_product(db, business_id, item.product_name)
            if product:
                item.product_id = product.id
                item.product_name = product.name
                item.available_stock = product.stock_quantity
                item.unit_price_paise = product.selling_price_paise
                item.matched = True
                if item.unit and item.unit != product.unit:
                    missing.append(f"unit_mismatch:{product.name}")
                    extraction.clarification_required = True
                    extraction.clarification_question = (
                        f"{product.name} is stored in {product.unit}. Please confirm the unit."
                    )
                if item.unit is None:
                    item.unit = None
            else:
                item.matched = False
                missing.append(f"product_match:{item.product_name}")
                extraction.clarification_required = True
                extraction.clarification_question = (
                    f"I could not find product {item.product_name} in inventory."
                )
            validated_items.append(item)
        extraction.items = validated_items
        if extraction.delivery_date is None and "delivery_date" not in missing:
            missing.append("delivery_date")
            extraction.clarification_required = True
            extraction.clarification_question = extraction.clarification_question or "When should this order be delivered?"

    elif extraction.intent == "update_inventory":
        product = _match_product(db, business_id, extraction.product_name)
        if product:
            extraction.product_id = product.id
            extraction.product_name = product.name
            if extraction.unit and extraction.unit != product.unit:
                missing.append("unit")
                extraction.clarification_required = True
                extraction.clarification_question = f"{product.name} is stored in {product.unit}."
        elif extraction.product_name:
            missing.append("product_match")
            extraction.clarification_required = True
            extraction.clarification_question = f"I could not find product {extraction.product_name}."

    elif extraction.intent == "record_payment":
        customer = _match_customer(db, business_id, extraction.customer_name)
        if customer:
            extraction.customer_id = customer.id
            extraction.customer_name = customer.name
        elif extraction.customer_name:
            missing.append("customer_match")
            extraction.clarification_required = True
            extraction.clarification_question = f"I could not find a customer named {extraction.customer_name}."

    extraction.missing_fields = list(dict.fromkeys(missing))
    if extraction.missing_fields and extraction.intent in {"create_order", "update_inventory", "record_payment"}:
        extraction.clarification_required = True
    return extraction


def _reply_for(extraction: ExtractionResult, db: Session, business: Business, language: str) -> str:
    if extraction.clarification_required:
        return extraction.clarification_question or "Please clarify the missing details before I continue."

    if extraction.intent == "create_order":
        lines = [
            f"I understood a new order for {extraction.customer_name}.",
            f"Delivery date: {extraction.delivery_date}.",
        ]
        for item in extraction.items:
            stock_note = ""
            if item.available_stock is not None and item.quantity is not None:
                if Decimal(item.available_stock) < Decimal(item.quantity):
                    stock_note = f" — not enough stock (available {item.available_stock} {item.unit})"
                else:
                    stock_note = f" — in stock ({item.available_stock} {item.unit})"
            lines.append(f"- {item.product_name}: {item.quantity} {item.unit}{stock_note}")
        lines.append("Please review and confirm before I save this order.")
        return " ".join(lines) if language != "hi" else "ऑर्डर तैयार है। कृपया पुष्टि करें। " + " ".join(lines)

    if extraction.intent == "update_inventory":
        return (
            f"I understood a stock increase for {extraction.product_name}: "
            f"{extraction.quantity} {extraction.unit}. Please confirm before inventory is updated."
        )

    if extraction.intent == "record_payment":
        amount = format_inr(int(Decimal(extraction.amount) * 100)) if extraction.amount is not None else ""
        return (
            f"I understood a payment of {amount} from {extraction.customer_name}. "
            "Please confirm before I record it."
        )

    if extraction.intent == "check_stock":
        parts = []
        for item in extraction.items:
            product = _match_product(db, business.id, item.product_name)
            if product:
                parts.append(f"{product.name}: {product.stock_quantity} {product.unit}")
        return "Current stock — " + "; ".join(parts) if parts else "I could not find that product."

    if extraction.intent == "check_customer_balance":
        if extraction.customer_name:
            customer = _match_customer(db, business.id, extraction.customer_name)
            if not customer:
                return f"I could not find customer {extraction.customer_name}."
            totals = customer_totals(db, business.id, customer.id)
            return (
                f"{customer.name} has purchased {format_inr(totals['total_purchases_paise'])}, "
                f"paid {format_inr(totals['total_payments_paise'])}, "
                f"and still owes {format_inr(totals['outstanding_paise'])}."
            )
        rows = business_outstanding(db, business.id)
        total = sum(row["outstanding_paise"] for row in rows)
        details = ", ".join(
            f"{row['customer_name']} {format_inr(row['outstanding_paise'])}"
            for row in rows
            if row["outstanding_paise"] > 0
        )
        return f"Customers still owe {format_inr(total)}. {details}".strip()

    if extraction.intent == "summarize_sales":
        from app.services.dashboard import dashboard_summary

        summary = dashboard_summary(db, business)
        return (
            f"Today's sales are {format_inr(summary['today_sales_paise'])} "
            f"from {summary['today_orders']} orders."
        )

    if extraction.intent == "list_pending_orders":
        from app.models import Order

        orders = (
            db.query(Order)
            .filter(Order.business_id == business.id, Order.status.in_(["draft", "pending_confirmation", "confirmed"]))
            .all()
        )
        if not orders:
            return "There are no pending orders."
        return "Pending orders: " + ", ".join(f"{order.order_number} ({order.status})" for order in orders)

    if extraction.intent == "low_stock_and_outstanding":
        products = (
            db.query(Product)
            .filter(Product.business_id == business.id, Product.archived.is_(False))
            .all()
        )
        low = [p for p in products if Decimal(p.stock_quantity) <= Decimal(p.min_stock)]
        rows = business_outstanding(db, business.id)
        total = sum(max(row["outstanding_paise"], 0) for row in rows)
        low_text = ", ".join(f"{p.name} ({p.stock_quantity} {p.unit})" for p in low) or "none"
        owed = ", ".join(
            f"{row['customer_name']} {format_inr(row['outstanding_paise'])}"
            for row in rows
            if row["outstanding_paise"] > 0
        ) or "none"
        return (
            f"Products running low: {low_text}. "
            f"Customers still owe {format_inr(total)}. {owed}."
        )

    return "I can help with orders, stock, payments, and shop questions. Please try a clearer instruction."


def get_or_create_conversation(
    db: Session, business: Business, user: User, conversation_id: int | None
) -> AIConversation:
    if conversation_id:
        conversation = (
            db.query(AIConversation)
            .filter(
                AIConversation.id == conversation_id,
                AIConversation.business_id == business.id,
                AIConversation.user_id == user.id,
            )
            .first()
        )
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conversation
    conversation = AIConversation(business_id=business.id, user_id=user.id, title="Shop assistant")
    db.add(conversation)
    db.flush()
    return conversation


def handle_message(
    db: Session,
    *,
    business: Business,
    user: User,
    text: str,
    conversation_id: int | None,
    language: str | None,
) -> dict:
    provider = get_provider()
    extraction, mode, label = provider.extract(text, language)
    extraction = validate_extraction(db, business.id, extraction)
    conversation = get_or_create_conversation(db, business, user, conversation_id)

    user_message = AIMessage(
        conversation_id=conversation.id,
        role="user",
        content=text,
        provider_mode=mode,
    )
    db.add(user_message)
    db.flush()

    reply = _reply_for(extraction, db, business, language or extraction.language)
    requires_confirmation = (
        extraction.intent in {"create_order", "update_inventory", "record_payment"}
        and not extraction.clarification_required
    )
    assistant_message = AIMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=reply,
        extraction_json=extraction.model_dump_json(),
        provider_mode=mode,
    )
    db.add(assistant_message)
    db.flush()

    preview = None
    if extraction.intent == "create_order":
        preview = {
            "customer_name": extraction.customer_name,
            "customer_id": extraction.customer_id,
            "delivery_date": extraction.delivery_date.isoformat() if extraction.delivery_date else None,
            "items": [item.model_dump(mode="json") for item in extraction.items],
        }

    return {
        "conversation_id": conversation.id,
        "message_id": assistant_message.id,
        "provider_mode": mode,
        "provider_label": label,
        "reply": reply,
        "extraction": extraction.model_dump(mode="json"),
        "preview": preview,
        "requires_confirmation": requires_confirmation,
        "clarification_required": extraction.clarification_required,
        "clarification_question": extraction.clarification_question,
    }


def confirm_action(
    db: Session,
    *,
    business: Business,
    user: User,
    conversation_id: int,
    message_id: int,
    extraction_override: ExtractionResult | None,
) -> dict:
    conversation = get_or_create_conversation(db, business, user, conversation_id)
    message = (
        db.query(AIMessage)
        .filter(AIMessage.id == message_id, AIMessage.conversation_id == conversation.id)
        .first()
    )
    if not message or not message.extraction_json:
        raise HTTPException(status_code=404, detail="No extracted action found to confirm")

    extraction = extraction_override or ExtractionResult.model_validate_json(message.extraction_json)
    extraction = validate_extraction(db, business.id, extraction)
    if extraction.clarification_required:
        raise HTTPException(
            status_code=400,
            detail={
                "code": "clarification_required",
                "message": extraction.clarification_question or "More information is required",
                "extraction": extraction.model_dump(mode="json"),
            },
        )

    result: dict
    if extraction.intent == "create_order":
        if not extraction.customer_id or not extraction.items:
            raise HTTPException(status_code=400, detail="Order is missing customer or items")
        payload = OrderCreate(
            customer_id=extraction.customer_id,
            delivery_date=extraction.delivery_date,
            notes=extraction.notes,
            items=[
                OrderItemIn(product_id=item.product_id, quantity=item.quantity, unit=item.unit)
                for item in extraction.items
                if item.product_id and item.quantity
            ],
        )
        order = create_order(db, business.id, payload)
        order = confirm_order(db, business.id, order.id, user)
        result = {"action": "create_order", "order": serialize_order(order)}
        reply = f"Order {order.order_number} confirmed for {order.customer.name}. Inventory has been updated."

    elif extraction.intent == "update_inventory":
        product = db.get(Product, extraction.product_id)
        if not product or product.business_id != business.id:
            raise HTTPException(status_code=404, detail="Product not found")
        apply_stock_change(
            db,
            business_id=business.id,
            product=product,
            quantity_delta=Decimal(extraction.quantity),
            movement_type="stock_in",
            user=user,
            notes="Confirmed from assistant",
        )
        result = {
            "action": "update_inventory",
            "product_id": product.id,
            "stock_quantity": str(product.stock_quantity),
        }
        reply = f"Stock updated. {product.name} is now {product.stock_quantity} {product.unit}."

    elif extraction.intent == "record_payment":
        payment = record_payment(
            db,
            business.id,
            PaymentCreate(
                customer_id=extraction.customer_id,
                amount=extraction.amount,
                method=extraction.payment_method or "cash",
                notes="Recorded from assistant",
            ),
        )
        totals = customer_totals(db, business.id, extraction.customer_id)
        result = {
            "action": "record_payment",
            "payment_id": payment.id,
            "outstanding_paise": totals["outstanding_paise"],
        }
        reply = (
            f"Payment recorded. {extraction.customer_name} now owes "
            f"{format_inr(totals['outstanding_paise'])}."
        )
    else:
        raise HTTPException(status_code=400, detail="This assistant result does not require confirmation")

    refresh_reminders(db, business.id)
    db.add(
        AIMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=reply,
            provider_mode=message.provider_mode,
        )
    )
    db.flush()
    return {"reply": reply, "result": result, "provider_mode": message.provider_mode}
