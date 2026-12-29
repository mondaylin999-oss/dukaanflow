from datetime import datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.money import format_inr
from app.models import Order, Product, Reminder
from app.services.balances import business_outstanding


def refresh_reminders(db: Session, business_id: int) -> None:
    """Generate in-app reminders from current business data. Does not send SMS or WhatsApp."""
    now = datetime.now(timezone.utc)
    today = now.date()

    open_reminders = (
        db.query(Reminder)
        .filter(Reminder.business_id == business_id, Reminder.status == "open")
        .all()
    )
    existing_keys = {(row.reminder_type, row.related_type, row.related_id) for row in open_reminders}

    upcoming = (
        db.query(Order)
        .filter(
            Order.business_id == business_id,
            Order.status.in_(["confirmed", "processing", "ready_for_delivery"]),
            Order.delivery_date.is_not(None),
            Order.delivery_date <= today + timedelta(days=2),
        )
        .all()
    )
    for order in upcoming:
        key = ("delivery", "order", order.id)
        if key in existing_keys:
            continue
        db.add(
            Reminder(
                business_id=business_id,
                reminder_type="delivery",
                title=f"Upcoming delivery {order.order_number}",
                message=f"Deliver order {order.order_number} on {order.delivery_date}.",
                due_at=datetime.combine(order.delivery_date, datetime.min.time(), tzinfo=timezone.utc),
                related_type="order",
                related_id=order.id,
            )
        )

    pending = (
        db.query(Order)
        .filter(Order.business_id == business_id, Order.status.in_(["draft", "pending_confirmation"]))
        .all()
    )
    for order in pending:
        key = ("pending_order", "order", order.id)
        if key in existing_keys:
            continue
        db.add(
            Reminder(
                business_id=business_id,
                reminder_type="pending_order",
                title=f"Pending order {order.order_number}",
                message=f"Order {order.order_number} still needs confirmation.",
                due_at=now,
                related_type="order",
                related_id=order.id,
            )
        )

    products = (
        db.query(Product)
        .filter(Product.business_id == business_id, Product.archived.is_(False))
        .all()
    )
    for product in products:
        if Decimal(product.stock_quantity) > Decimal(product.min_stock):
            continue
        key = ("low_stock", "product", product.id)
        if key in existing_keys:
            continue
        db.add(
            Reminder(
                business_id=business_id,
                reminder_type="low_stock",
                title=f"Low stock: {product.name}",
                message=f"{product.name} is at {product.stock_quantity} {product.unit}. Minimum is {product.min_stock} {product.unit}.",
                due_at=now,
                related_type="product",
                related_id=product.id,
            )
        )

    outstanding_by_customer = {row["customer_id"]: row for row in business_outstanding(db, business_id)}
    for reminder in open_reminders:
        if reminder.reminder_type != "payment" or reminder.related_id is None:
            continue
        current = outstanding_by_customer.get(reminder.related_id)
        if not current or current["outstanding_paise"] <= 0:
            reminder.status = "done"
        else:
            reminder.message = f"{current['customer_name']} still owes {format_inr(current['outstanding_paise'])}."

    for row in outstanding_by_customer.values():
        if row["outstanding_paise"] <= 0:
            continue
        key = ("payment", "customer", row["customer_id"])
        if key in existing_keys:
            continue
        db.add(
            Reminder(
                business_id=business_id,
                reminder_type="payment",
                title=f"Outstanding payment: {row['customer_name']}",
                message=f"{row['customer_name']} still owes {format_inr(row['outstanding_paise'])}.",
                due_at=now,
                related_type="customer",
                related_id=row["customer_id"],
            )
        )
    db.flush()
