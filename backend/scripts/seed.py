"""Reproducible demo seed for Raj Grocery Store."""

from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from app.core.money import to_paise
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (
    Business,
    BusinessMember,
    BusinessSettings,
    Customer,
    InventoryMovement,
    Order,
    OrderItem,
    Payment,
    Product,
    User,
)
from app.services.payments import _refresh_payment_status
from app.services.reminders import refresh_reminders

DEMO_EMAIL = "owner@rajgrocery.demo"
DEMO_PASSWORD = "DukaanFlow123!"


def seed_if_needed() -> None:
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.email == DEMO_EMAIL).first()
        if existing:
            return
        seed(db)
        db.commit()
    finally:
        db.close()


def seed(db) -> None:
    user = User(
        email=DEMO_EMAIL,
        password_hash=hash_password(DEMO_PASSWORD),
        full_name="Raj Grocery Owner",
    )
    db.add(user)
    db.flush()

    business = Business(name="Raj Grocery Store", owner_id=user.id, timezone="Asia/Kolkata", currency="INR")
    db.add(business)
    db.flush()
    db.add(BusinessMember(business_id=business.id, user_id=user.id, role="owner"))
    db.add(BusinessSettings(business_id=business.id, language="en", currency="INR", timezone="Asia/Kolkata"))

    customers = {
        "Raj": Customer(business_id=business.id, name="Raj", phone="9876500001", address="12 Market Road", notes="Regular wholesale buyer"),
        "Priya": Customer(business_id=business.id, name="Priya", phone="9876500002", address="4 Temple Street", notes="Prefers morning delivery"),
        "Amit": Customer(business_id=business.id, name="Amit", phone="9876500003", address="88 Station Road", notes="Pays weekly"),
        "Neha": Customer(business_id=business.id, name="Neha", phone="9876500004", address="21 Lake View", notes="Retail customer"),
    }
    for customer in customers.values():
        db.add(customer)
    db.flush()

    products_spec = [
        ("Rice", "RICE", "kg", "100", "20", "48", "60"),
        ("Wheat Flour", "ATTA", "kg", "80", "15", "32", "42"),
        ("Onions", "ONION", "kg", "45", "10", "22", "30"),
        ("Potatoes", "POTATO", "kg", "18", "20", "16", "24"),
        ("Milk", "MILK", "packet", "24", "12", "24", "28"),
        ("Cooking Oil", "OIL", "box", "8", "6", "720", "850"),
        ("Sugar", "SUGAR", "kg", "35", "10", "38", "46"),
    ]
    products = {}
    for name, sku, unit, stock, minimum, purchase, selling in products_spec:
        product = Product(
            business_id=business.id,
            name=name,
            sku=sku,
            unit=unit,
            stock_quantity=Decimal(stock),
            min_stock=Decimal(minimum),
            purchase_price_paise=to_paise(purchase),
            selling_price_paise=to_paise(selling),
        )
        db.add(product)
        db.flush()
        db.add(
            InventoryMovement(
                business_id=business.id,
                product_id=product.id,
                movement_type="opening_stock",
                quantity=Decimal(stock),
                unit=unit,
                stock_after=Decimal(stock),
                notes="Seed opening stock",
                created_by=user.id,
            )
        )
        products[name] = product

    today = date.today()
    yesterday = today - timedelta(days=1)

    def add_order(number, customer, items, status, order_date, delivery, deducted):
        order = Order(
            business_id=business.id,
            customer_id=customers[customer].id,
            order_number=number,
            status=status,
            payment_status="unpaid",
            order_date=order_date,
            delivery_date=delivery,
            notes="Seed order",
            inventory_deducted=deducted,
        )
        db.add(order)
        db.flush()
        total = 0
        for product_name, qty in items:
            product = products[product_name]
            quantity = Decimal(qty)
            line = int(quantity * product.selling_price_paise)
            total += line
            db.add(
                OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    product_name=product.name,
                    quantity=quantity,
                    unit=product.unit,
                    unit_price_paise=product.selling_price_paise,
                    line_total_paise=line,
                )
            )
            if deducted:
                product.stock_quantity = Decimal(product.stock_quantity) - quantity
                db.add(
                    InventoryMovement(
                        business_id=business.id,
                        product_id=product.id,
                        movement_type="order_deduction",
                        quantity=quantity,
                        unit=product.unit,
                        stock_after=product.stock_quantity,
                        reference_type="order",
                        reference_id=order.id,
                        notes=f"Seed deduction for {number}",
                        created_by=user.id,
                    )
                )
        order.total_paise = total
        return order

    add_order("DF-001-0001", "Raj", [("Rice", "30"), ("Onions", "10"), ("Sugar", "15")], "delivered", yesterday, yesterday, True)
    add_order("DF-001-0002", "Priya", [("Milk", "6"), ("Sugar", "4")], "confirmed", today, today + timedelta(days=1), True)
    add_order("DF-001-0003", "Amit", [("Wheat Flour", "8"), ("Cooking Oil", "1")], "ready_for_delivery", today, today, True)
    add_order("DF-001-0004", "Neha", [("Potatoes", "3")], "pending_confirmation", today, today + timedelta(days=1), False)

    db.add(
        Payment(
            business_id=business.id,
            customer_id=customers["Raj"].id,
            amount_paise=to_paise("400"),
            method="cash",
            paid_at=datetime.now(timezone.utc) - timedelta(days=1),
            notes="Partial payment",
        )
    )
    db.add(
        Payment(
            business_id=business.id,
            customer_id=customers["Priya"].id,
            amount_paise=to_paise("200"),
            method="upi",
            paid_at=datetime.now(timezone.utc),
            notes="UPI payment",
        )
    )
    db.flush()
    for customer in customers.values():
        _refresh_payment_status(db, business.id, customer.id)
    refresh_reminders(db, business.id)


if __name__ == "__main__":
    seed_if_needed()
    print("Seed complete. Demo login: owner@rajgrocery.demo / DukaanFlow123!")
