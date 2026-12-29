from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.money import line_total_paise
from app.models import Customer, Order, OrderItem, Product, User
from app.services.inventory import apply_stock_change

ALLOWED_STATUSES = {
    "draft",
    "pending_confirmation",
    "confirmed",
    "processing",
    "ready_for_delivery",
    "delivered",
    "cancelled",
}

CONFIRMABLE = {"draft", "pending_confirmation"}


def next_order_number(db: Session, business_id: int) -> str:
    count = db.query(Order).filter(Order.business_id == business_id).count()
    return f"DF-{business_id:03d}-{count + 1:04d}"


def get_order(db: Session, business_id: int, order_id: int) -> Order:
    order = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.customer))
        .filter(Order.id == order_id, Order.business_id == business_id)
        .first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def serialize_order(order: Order) -> dict:
    return {
        "id": order.id,
        "order_number": order.order_number,
        "customer_id": order.customer_id,
        "customer_name": order.customer.name if order.customer else None,
        "status": order.status,
        "payment_status": order.payment_status,
        "order_date": order.order_date,
        "delivery_date": order.delivery_date,
        "notes": order.notes,
        "total_paise": order.total_paise,
        "inventory_deducted": order.inventory_deducted,
        "created_at": order.created_at,
        "items": [
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit": item.unit,
                "unit_price_paise": item.unit_price_paise,
                "line_total_paise": item.line_total_paise,
            }
            for item in order.items
        ],
    }


def _load_customer(db: Session, business_id: int, customer_id: int) -> Customer:
    customer = (
        db.query(Customer)
        .filter(Customer.id == customer_id, Customer.business_id == business_id)
        .first()
    )
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return customer


def _build_items(db: Session, business_id: int, items_in) -> tuple[list[OrderItem], int]:
    built: list[OrderItem] = []
    total = 0
    for item in items_in:
        product = (
            db.query(Product)
            .filter(
                Product.id == item.product_id,
                Product.business_id == business_id,
                Product.archived.is_(False),
            )
            .first()
        )
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        unit = item.unit or product.unit
        if unit != product.unit:
            raise HTTPException(
                status_code=400,
                detail=f"Unit mismatch for {product.name}. Expected {product.unit}, got {unit}.",
            )
        quantity = Decimal(str(item.quantity))
        line = line_total_paise(quantity, product.selling_price_paise)
        total += line
        built.append(
            OrderItem(
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                unit=product.unit,
                unit_price_paise=product.selling_price_paise,
                line_total_paise=line,
            )
        )
    return built, total


def create_order(db: Session, business_id: int, payload) -> Order:
    _load_customer(db, business_id, payload.customer_id)
    items, total = _build_items(db, business_id, payload.items)
    status = payload.status if payload.status in ALLOWED_STATUSES else "pending_confirmation"
    if status not in {"draft", "pending_confirmation"}:
        status = "pending_confirmation"
    order = Order(
        business_id=business_id,
        customer_id=payload.customer_id,
        order_number=next_order_number(db, business_id),
        status=status,
        payment_status="unpaid",
        order_date=date.today(),
        delivery_date=payload.delivery_date,
        notes=payload.notes,
        total_paise=total,
        inventory_deducted=False,
        items=items,
    )
    db.add(order)
    db.flush()
    return get_order(db, business_id, order.id)


def update_order(db: Session, business_id: int, order_id: int, payload) -> Order:
    order = get_order(db, business_id, order_id)
    if order.status in {"cancelled", "delivered"}:
        raise HTTPException(status_code=400, detail="This order can no longer be edited")
    if payload.customer_id is not None:
        _load_customer(db, business_id, payload.customer_id)
        order.customer_id = payload.customer_id
    if payload.delivery_date is not None:
        order.delivery_date = payload.delivery_date
    if payload.notes is not None:
        order.notes = payload.notes
    if payload.items is not None:
        if order.inventory_deducted:
            raise HTTPException(status_code=400, detail="Confirmed orders cannot change items")
        order.items.clear()
        db.flush()
        items, total = _build_items(db, business_id, payload.items)
        order.items.extend(items)
        order.total_paise = total
    if payload.status is not None:
        if payload.status not in ALLOWED_STATUSES:
            raise HTTPException(status_code=400, detail="Invalid order status")
        if payload.status == "confirmed":
            raise HTTPException(status_code=400, detail="Use the confirm endpoint to confirm an order")
        order.status = payload.status
    db.flush()
    return get_order(db, business_id, order.id)


def confirm_order(db: Session, business_id: int, order_id: int, user: User) -> Order:
    order = get_order(db, business_id, order_id)
    if order.status == "cancelled":
        raise HTTPException(status_code=400, detail="Cancelled orders cannot be confirmed")
    if order.inventory_deducted:
        raise HTTPException(status_code=409, detail="Order already confirmed; inventory was already deducted")
    if order.status not in CONFIRMABLE and order.status != "confirmed":
        raise HTTPException(status_code=400, detail=f"Order in status {order.status} cannot be confirmed")

    shortages = []
    for item in order.items:
        product = db.get(Product, item.product_id)
        if not product or product.business_id != business_id:
            raise HTTPException(status_code=404, detail=f"Product {item.product_name} not found")
        if Decimal(product.stock_quantity) < Decimal(item.quantity):
            shortages.append(
                {
                    "product_id": product.id,
                    "product_name": product.name,
                    "available": str(product.stock_quantity),
                    "required": str(item.quantity),
                    "unit": product.unit,
                }
            )
    if shortages:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "insufficient_stock",
                "message": "Cannot confirm order because one or more products do not have enough stock.",
                "shortages": shortages,
            },
        )

    for item in order.items:
        product = db.get(Product, item.product_id)
        apply_stock_change(
            db,
            business_id=business_id,
            product=product,
            quantity_delta=-Decimal(item.quantity),
            movement_type="order_deduction",
            user=user,
            reference_type="order",
            reference_id=order.id,
            notes=f"Deducted for order {order.order_number}",
        )

    order.inventory_deducted = True
    order.status = "confirmed"
    db.flush()
    return get_order(db, business_id, order.id)


def cancel_order(db: Session, business_id: int, order_id: int, user: User) -> Order:
    order = get_order(db, business_id, order_id)
    if order.status == "cancelled":
        raise HTTPException(status_code=400, detail="Order is already cancelled")
    if order.inventory_deducted:
        for item in order.items:
            product = db.get(Product, item.product_id)
            apply_stock_change(
                db,
                business_id=business_id,
                product=product,
                quantity_delta=Decimal(item.quantity),
                movement_type="order_restore",
                user=user,
                reference_type="order",
                reference_id=order.id,
                notes=f"Restored after cancelling {order.order_number}",
            )
        order.inventory_deducted = False
    order.status = "cancelled"
    db.flush()
    return get_order(db, business_id, order.id)
