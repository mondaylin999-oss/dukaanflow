from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Customer, Order, Payment

CONFIRMED_STATUSES = {
    "confirmed",
    "processing",
    "ready_for_delivery",
    "delivered",
}


def customer_totals(db: Session, business_id: int, customer_id: int) -> dict[str, int]:
    purchases = (
        db.query(func.coalesce(func.sum(Order.total_paise), 0))
        .filter(
            Order.business_id == business_id,
            Order.customer_id == customer_id,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .scalar()
    )
    payments = (
        db.query(func.coalesce(func.sum(Payment.amount_paise), 0))
        .filter(Payment.business_id == business_id, Payment.customer_id == customer_id)
        .scalar()
    )
    purchases_i = int(purchases or 0)
    payments_i = int(payments or 0)
    return {
        "total_purchases_paise": purchases_i,
        "total_payments_paise": payments_i,
        "outstanding_paise": purchases_i - payments_i,
    }


def business_outstanding(db: Session, business_id: int) -> list[dict]:
    customers = db.query(Customer).filter(Customer.business_id == business_id).all()
    rows = []
    for customer in customers:
        totals = customer_totals(db, business_id, customer.id)
        if totals["outstanding_paise"] != 0 or totals["total_purchases_paise"] != 0:
            rows.append(
                {
                    "customer_id": customer.id,
                    "customer_name": customer.name,
                    **totals,
                }
            )
    rows.sort(key=lambda item: item["outstanding_paise"], reverse=True)
    return rows
