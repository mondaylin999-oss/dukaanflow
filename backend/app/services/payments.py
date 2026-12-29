from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.money import to_paise
from app.models import Customer, Order, Payment
from app.services.balances import CONFIRMED_STATUSES, customer_totals


def record_payment(db: Session, business_id: int, payload) -> Payment:
    customer = (
        db.query(Customer)
        .filter(Customer.id == payload.customer_id, Customer.business_id == business_id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    amount_paise = to_paise(payload.amount)
    if amount_paise <= 0:
        raise HTTPException(status_code=400, detail="Payment amount must be greater than zero")

    order = None
    if payload.order_id:
        order = (
            db.query(Order)
            .filter(Order.id == payload.order_id, Order.business_id == business_id)
            .first()
        )
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")
        if order.customer_id != customer.id:
            raise HTTPException(status_code=400, detail="Order does not belong to this customer")

    payment = Payment(
        business_id=business_id,
        customer_id=customer.id,
        order_id=payload.order_id,
        amount_paise=amount_paise,
        method=payload.method or "cash",
        paid_at=payload.paid_at or datetime.now(timezone.utc),
        notes=payload.notes,
    )
    db.add(payment)
    db.flush()
    _refresh_payment_status(db, business_id, customer.id)
    return payment


def _refresh_payment_status(db: Session, business_id: int, customer_id: int) -> None:
    totals = customer_totals(db, business_id, customer_id)
    remaining_paid = totals["total_payments_paise"]
    orders = (
        db.query(Order)
        .filter(
            Order.business_id == business_id,
            Order.customer_id == customer_id,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .order_by(Order.order_date.asc(), Order.id.asc())
        .all()
    )
    for order in orders:
        if remaining_paid >= order.total_paise:
            order.payment_status = "paid"
            remaining_paid -= order.total_paise
        elif remaining_paid > 0:
            order.payment_status = "partial"
            remaining_paid = 0
        else:
            order.payment_status = "unpaid"
