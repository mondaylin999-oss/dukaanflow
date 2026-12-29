from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import InventoryMovement, Product, User


def apply_stock_change(
    db: Session,
    *,
    business_id: int,
    product: Product,
    quantity_delta: Decimal,
    movement_type: str,
    user: User | None,
    reference_type: str | None = None,
    reference_id: int | None = None,
    notes: str | None = None,
    allow_negative: bool = False,
) -> InventoryMovement:
    new_stock = Decimal(product.stock_quantity) + Decimal(quantity_delta)
    if new_stock < 0 and not allow_negative:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "insufficient_stock",
                "message": f"Insufficient stock for {product.name}. Available {product.stock_quantity} {product.unit}.",
                "product_id": product.id,
                "available": str(product.stock_quantity),
                "requested_delta": str(quantity_delta),
            },
        )
    product.stock_quantity = new_stock
    movement = InventoryMovement(
        business_id=business_id,
        product_id=product.id,
        movement_type=movement_type,
        quantity=abs(Decimal(quantity_delta)),
        unit=product.unit,
        stock_after=new_stock,
        reference_type=reference_type,
        reference_id=reference_id,
        notes=notes,
        created_by=user.id if user else None,
    )
    db.add(movement)
    return movement
