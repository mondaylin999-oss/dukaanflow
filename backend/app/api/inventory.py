from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.core.deps import get_current_business, get_current_user
from app.core.money import to_paise
from app.db.session import get_db
from app.models import Business, InventoryMovement, Product, User
from app.schemas.catalog import InventoryAdjustment, MovementOut, ProductCreate, ProductOut, ProductUpdate
from app.services.inventory import apply_stock_change
from app.services.reminders import refresh_reminders

router = APIRouter(tags=["inventory"])


def _product_out(product: Product) -> dict:
    return {
        "id": product.id,
        "name": product.name,
        "sku": product.sku,
        "unit": product.unit,
        "stock_quantity": product.stock_quantity,
        "min_stock": product.min_stock,
        "purchase_price_paise": product.purchase_price_paise,
        "selling_price_paise": product.selling_price_paise,
        "archived": product.archived,
        "low_stock": Decimal(product.stock_quantity) <= Decimal(product.min_stock),
        "created_at": product.created_at,
    }


@router.get("/api/products", response_model=list[ProductOut])
def list_products(
    include_archived: bool = False,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    query = db.query(Product).filter(Product.business_id == business.id)
    if not include_archived:
        query = query.filter(Product.archived.is_(False))
    return [_product_out(product) for product in query.order_by(Product.name).all()]


@router.post("/api/products", response_model=ProductOut)
def create_product(
    payload: ProductCreate,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing = (
        db.query(Product)
        .filter(Product.business_id == business.id, Product.name.ilike(payload.name.strip()))
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="A product with this name already exists")
    product = Product(
        business_id=business.id,
        name=payload.name.strip(),
        sku=payload.sku,
        unit=payload.unit,
        stock_quantity=payload.stock_quantity,
        min_stock=payload.min_stock,
        purchase_price_paise=to_paise(payload.purchase_price),
        selling_price_paise=to_paise(payload.selling_price),
    )
    db.add(product)
    db.flush()
    if payload.stock_quantity > 0:
        db.add(
            InventoryMovement(
                business_id=business.id,
                product_id=product.id,
                movement_type="opening_stock",
                quantity=payload.stock_quantity,
                unit=product.unit,
                stock_after=payload.stock_quantity,
                notes="Opening stock recorded at product creation",
                created_by=user.id,
            )
        )
    db.commit()
    db.refresh(product)
    return _product_out(product)


@router.get("/api/products/{product_id}")
def get_product(
    product_id: int,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.business_id == business.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    movements = (
        db.query(InventoryMovement)
        .filter(InventoryMovement.business_id == business.id, InventoryMovement.product_id == product.id)
        .order_by(InventoryMovement.created_at.desc())
        .all()
    )
    return {
        **_product_out(product),
        "movements": [
            {
                "id": movement.id,
                "product_id": movement.product_id,
                "product_name": product.name,
                "movement_type": movement.movement_type,
                "quantity": movement.quantity,
                "unit": movement.unit,
                "stock_after": movement.stock_after,
                "reference_type": movement.reference_type,
                "reference_id": movement.reference_id,
                "notes": movement.notes,
                "created_at": movement.created_at,
            }
            for movement in movements
        ],
    }


@router.patch("/api/products/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.business_id == business.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    data = payload.model_dump(exclude_unset=True)
    if "purchase_price" in data:
        product.purchase_price_paise = to_paise(data.pop("purchase_price"))
    if "selling_price" in data:
        product.selling_price_paise = to_paise(data.pop("selling_price"))
    for key, value in data.items():
        setattr(product, key, value)
    db.commit()
    db.refresh(product)
    return _product_out(product)


@router.delete("/api/products/{product_id}", response_model=ProductOut)
def archive_product(
    product_id: int,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.business_id == business.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.archived = True
    db.commit()
    db.refresh(product)
    return _product_out(product)


@router.get("/api/inventory/movements", response_model=list[MovementOut])
def list_movements(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    movements = (
        db.query(InventoryMovement)
        .options(joinedload(InventoryMovement.product))
        .filter(InventoryMovement.business_id == business.id)
        .order_by(InventoryMovement.created_at.desc())
        .limit(200)
        .all()
    )
    return [
        {
            "id": movement.id,
            "product_id": movement.product_id,
            "product_name": movement.product.name if movement.product else None,
            "movement_type": movement.movement_type,
            "quantity": movement.quantity,
            "unit": movement.unit,
            "stock_after": movement.stock_after,
            "reference_type": movement.reference_type,
            "reference_id": movement.reference_id,
            "notes": movement.notes,
            "created_at": movement.created_at,
        }
        for movement in movements
    ]


@router.post("/api/inventory/adjustments")
def adjust_inventory(
    payload: InventoryAdjustment,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == payload.product_id, Product.business_id == business.id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    quantity = Decimal(payload.quantity)
    if payload.operation == "stock_in":
        delta = abs(quantity)
        movement_type = "stock_in"
    elif payload.operation == "stock_out":
        delta = -abs(quantity)
        movement_type = "stock_out"
    else:
        delta = quantity
        movement_type = "adjustment"
    movement = apply_stock_change(
        db,
        business_id=business.id,
        product=product,
        quantity_delta=delta,
        movement_type=movement_type,
        user=user,
        notes=payload.notes,
    )
    refresh_reminders(db, business.id)
    db.commit()
    return {
        "product": _product_out(product),
        "movement_id": movement.id,
        "stock_after": str(product.stock_quantity),
    }
