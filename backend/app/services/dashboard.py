from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.core.money import format_inr
from app.models import Business, Customer, Order, Payment, Product
from app.services.ai.provider import get_provider
from app.services.balances import CONFIRMED_STATUSES, business_outstanding
from app.services.orders import serialize_order


def dashboard_summary(db: Session, business: Business, language: str = "en") -> dict:
    today = date.today()
    today_orders = (
        db.query(Order)
        .filter(Order.business_id == business.id, Order.order_date == today, Order.status != "cancelled")
        .all()
    )
    today_sales = (
        db.query(func.coalesce(func.sum(Order.total_paise), 0))
        .filter(
            Order.business_id == business.id,
            Order.order_date == today,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .scalar()
    )
    pending_orders = (
        db.query(Order)
        .filter(
            Order.business_id == business.id,
            Order.status.in_(["draft", "pending_confirmation", "confirmed", "processing", "ready_for_delivery"]),
        )
        .count()
    )
    products = (
        db.query(Product)
        .filter(Product.business_id == business.id, Product.archived.is_(False))
        .all()
    )
    low_stock = [p for p in products if Decimal(p.stock_quantity) <= Decimal(p.min_stock)]
    outstanding_rows = business_outstanding(db, business.id)
    outstanding_total = sum(max(row["outstanding_paise"], 0) for row in outstanding_rows)

    recent_orders = (
        db.query(Order)
        .options(joinedload(Order.customer), joinedload(Order.items))
        .filter(Order.business_id == business.id)
        .order_by(Order.created_at.desc())
        .limit(6)
        .all()
    )
    recent_payments = (
        db.query(Payment)
        .filter(Payment.business_id == business.id)
        .order_by(Payment.paid_at.desc())
        .limit(6)
        .all()
    )
    upcoming = (
        db.query(Order)
        .options(joinedload(Order.customer), joinedload(Order.items))
        .filter(
            Order.business_id == business.id,
            Order.delivery_date.is_not(None),
            Order.delivery_date >= today,
            Order.status.in_(["confirmed", "processing", "ready_for_delivery"]),
        )
        .order_by(Order.delivery_date.asc())
        .limit(6)
        .all()
    )

    facts = {
        "today_sales_paise": int(today_sales or 0),
        "today_sales_formatted": format_inr(int(today_sales or 0)),
        "today_orders": len(today_orders),
        "pending_orders": pending_orders,
        "low_stock_count": len(low_stock),
        "outstanding_paise": outstanding_total,
        "outstanding_formatted": format_inr(outstanding_total),
    }
    summary_text, summary_mode = get_provider().summarize(facts, language)

    payment_rows = []
    for payment in recent_payments:
        customer = db.get(Customer, payment.customer_id)
        payment_rows.append(
            {
                "id": payment.id,
                "customer_name": customer.name if customer else None,
                "amount_paise": payment.amount_paise,
                "method": payment.method,
                "paid_at": payment.paid_at,
            }
        )

    return {
        "today_sales_paise": facts["today_sales_paise"],
        "today_orders": facts["today_orders"],
        "pending_orders": pending_orders,
        "low_stock_count": len(low_stock),
        "outstanding_paise": outstanding_total,
        "low_stock_products": [
            {
                "id": p.id,
                "name": p.name,
                "stock_quantity": p.stock_quantity,
                "min_stock": p.min_stock,
                "unit": p.unit,
            }
            for p in low_stock
        ],
        "outstanding_customers": outstanding_rows,
        "recent_orders": [serialize_order(order) for order in recent_orders],
        "recent_payments": payment_rows,
        "upcoming_deliveries": [serialize_order(order) for order in upcoming],
        "ai_summary": summary_text,
        "ai_summary_mode": summary_mode,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def insights_summary(db: Session, business: Business, language: str = "en") -> dict:
    from app.models import OrderItem

    products = (
        db.query(Product)
        .filter(Product.business_id == business.id, Product.archived.is_(False))
        .all()
    )
    low_stock = [
        {"id": p.id, "name": p.name, "stock_quantity": str(p.stock_quantity), "unit": p.unit}
        for p in products
        if Decimal(p.stock_quantity) <= Decimal(p.min_stock)
    ]
    frequent = (
        db.query(OrderItem.product_name, func.sum(OrderItem.quantity).label("qty"))
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.business_id == business.id, Order.status.in_(CONFIRMED_STATUSES))
        .group_by(OrderItem.product_name)
        .order_by(func.sum(OrderItem.quantity).desc())
        .limit(5)
        .all()
    )
    today = date.today()
    today_sales = (
        db.query(func.coalesce(func.sum(Order.total_paise), 0))
        .filter(
            Order.business_id == business.id,
            Order.order_date == today,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .scalar()
    )
    week_ago = today - timedelta(days=7)
    week_orders = (
        db.query(Order)
        .filter(
            Order.business_id == business.id,
            Order.order_date >= week_ago,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .count()
    )
    today_order_count = (
        db.query(Order)
        .filter(
            Order.business_id == business.id,
            Order.order_date == today,
            Order.status.in_(CONFIRMED_STATUSES),
        )
        .count()
    )
    pending_deliveries = (
        db.query(Order)
        .options(joinedload(Order.customer), joinedload(Order.items))
        .filter(
            Order.business_id == business.id,
            Order.status.in_(["confirmed", "processing", "ready_for_delivery"]),
        )
        .all()
    )
    outstanding = business_outstanding(db, business.id)
    facts = {
        "today_sales_formatted": format_inr(int(today_sales or 0)),
        "today_orders": today_order_count,
        "pending_orders": len(pending_deliveries),
        "low_stock_count": len(low_stock),
        "outstanding_formatted": format_inr(sum(max(row["outstanding_paise"], 0) for row in outstanding)),
        "frequent_products": [{"name": name, "quantity": str(qty)} for name, qty in frequent],
    }
    explanation, mode = get_provider().summarize(facts, language)
    unusual = week_orders >= 10
    return {
        "today_sales_paise": int(today_sales or 0),
        "frequent_products": facts["frequent_products"],
        "low_stock": low_stock,
        "outstanding_customers": outstanding,
        "pending_deliveries": [serialize_order(order) for order in pending_deliveries],
        "unusual_order_volume": unusual,
        "week_confirmed_orders": week_orders,
        "explanation": explanation,
        "explanation_mode": mode,
    }
