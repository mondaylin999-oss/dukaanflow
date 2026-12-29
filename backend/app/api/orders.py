from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_business, get_current_user
from app.db.session import get_db
from app.models import Business, Order, User
from app.schemas.catalog import OrderCreate, OrderUpdate
from app.services.orders import cancel_order, confirm_order, create_order, get_order, serialize_order, update_order
from app.services.reminders import refresh_reminders

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("")
def list_orders(
    status: str | None = None,
    customer_id: int | None = None,
    date_from: date | None = Query(default=None),
    date_to: date | None = Query(default=None),
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.customer))
        .filter(Order.business_id == business.id)
    )
    if status:
        query = query.filter(Order.status == status)
    if customer_id:
        query = query.filter(Order.customer_id == customer_id)
    if date_from:
        query = query.filter(Order.order_date >= date_from)
    if date_to:
        query = query.filter(Order.order_date <= date_to)
    orders = query.order_by(Order.created_at.desc()).all()
    return [serialize_order(order) for order in orders]


@router.post("")
def create_order_endpoint(
    payload: OrderCreate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    order = create_order(db, business.id, payload)
    refresh_reminders(db, business.id)
    db.commit()
    return serialize_order(get_order(db, business.id, order.id))


@router.get("/{order_id}")
def get_order_endpoint(
    order_id: int,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    return serialize_order(get_order(db, business.id, order_id))


@router.patch("/{order_id}")
def patch_order(
    order_id: int,
    payload: OrderUpdate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    order = update_order(db, business.id, order_id, payload)
    db.commit()
    return serialize_order(get_order(db, business.id, order.id))


@router.post("/{order_id}/confirm")
def confirm_order_endpoint(
    order_id: int,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = confirm_order(db, business.id, order_id, user)
    refresh_reminders(db, business.id)
    db.commit()
    return serialize_order(get_order(db, business.id, order.id))


@router.post("/{order_id}/cancel")
def cancel_order_endpoint(
    order_id: int,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = cancel_order(db, business.id, order_id, user)
    refresh_reminders(db, business.id)
    db.commit()
    return serialize_order(get_order(db, business.id, order.id))
