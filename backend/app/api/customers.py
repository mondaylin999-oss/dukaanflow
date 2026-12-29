from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_business
from app.db.session import get_db
from app.models import Business, Customer, Order, Payment
from app.schemas.catalog import CustomerCreate, CustomerOut, CustomerUpdate
from app.services.balances import customer_totals
from app.services.orders import serialize_order

router = APIRouter(prefix="/api/customers", tags=["customers"])


def _customer_out(db: Session, business_id: int, customer: Customer) -> dict:
    totals = customer_totals(db, business_id, customer.id)
    return {
        "id": customer.id,
        "name": customer.name,
        "phone": customer.phone,
        "address": customer.address,
        "notes": customer.notes,
        "created_at": customer.created_at,
        **totals,
    }


@router.get("", response_model=list[CustomerOut])
def list_customers(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    customers = db.query(Customer).filter(Customer.business_id == business.id).order_by(Customer.name).all()
    return [_customer_out(db, business.id, customer) for customer in customers]


@router.post("", response_model=CustomerOut)
def create_customer(
    payload: CustomerCreate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    customer = Customer(business_id=business.id, **payload.model_dump())
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return _customer_out(db, business.id, customer)


@router.get("/{customer_id}")
def get_customer(
    customer_id: int,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id, Customer.business_id == business.id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    orders = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.customer))
        .filter(Order.business_id == business.id, Order.customer_id == customer.id)
        .order_by(Order.created_at.desc())
        .all()
    )
    payments = (
        db.query(Payment)
        .filter(Payment.business_id == business.id, Payment.customer_id == customer.id)
        .order_by(Payment.paid_at.desc())
        .all()
    )
    return {
        **_customer_out(db, business.id, customer),
        "orders": [serialize_order(order) for order in orders],
        "payments": [
            {
                "id": payment.id,
                "amount_paise": payment.amount_paise,
                "method": payment.method,
                "paid_at": payment.paid_at,
                "notes": payment.notes,
                "order_id": payment.order_id,
            }
            for payment in payments
        ],
    }


@router.patch("/{customer_id}", response_model=CustomerOut)
def update_customer(
    customer_id: int,
    payload: CustomerUpdate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id, Customer.business_id == business.id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(customer, key, value)
    db.commit()
    db.refresh(customer)
    return _customer_out(db, business.id, customer)


@router.get("/{customer_id}/balance")
def customer_balance(
    customer_id: int,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id, Customer.business_id == business.id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return {"customer_id": customer.id, "customer_name": customer.name, **customer_totals(db, business.id, customer.id)}
