from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_business
from app.db.session import get_db
from app.models import Business, Customer, Payment
from app.schemas.catalog import PaymentCreate
from app.services.payments import record_payment
from app.services.reminders import refresh_reminders

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("")
def list_payments(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    payments = (
        db.query(Payment)
        .filter(Payment.business_id == business.id)
        .order_by(Payment.paid_at.desc())
        .all()
    )
    rows = []
    for payment in payments:
        customer = db.get(Customer, payment.customer_id)
        rows.append(
            {
                "id": payment.id,
                "customer_id": payment.customer_id,
                "customer_name": customer.name if customer else None,
                "order_id": payment.order_id,
                "amount_paise": payment.amount_paise,
                "method": payment.method,
                "paid_at": payment.paid_at,
                "notes": payment.notes,
                "created_at": payment.created_at,
            }
        )
    return rows


@router.post("")
def create_payment(
    payload: PaymentCreate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    payment = record_payment(db, business.id, payload)
    refresh_reminders(db, business.id)
    db.commit()
    db.refresh(payment)
    customer = db.get(Customer, payment.customer_id)
    return {
        "id": payment.id,
        "customer_id": payment.customer_id,
        "customer_name": customer.name if customer else None,
        "order_id": payment.order_id,
        "amount_paise": payment.amount_paise,
        "method": payment.method,
        "paid_at": payment.paid_at,
        "notes": payment.notes,
        "created_at": payment.created_at,
    }
