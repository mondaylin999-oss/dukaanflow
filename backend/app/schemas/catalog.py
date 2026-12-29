from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.schemas.common import ORMModel


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    phone: str | None = None
    address: str | None = None
    notes: str | None = None


class CustomerUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    phone: str | None = None
    address: str | None = None
    notes: str | None = None


class CustomerOut(ORMModel):
    id: int
    name: str
    phone: str | None
    address: str | None
    notes: str | None
    created_at: datetime
    total_purchases_paise: int = 0
    total_payments_paise: int = 0
    outstanding_paise: int = 0


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    sku: str | None = None
    unit: str = Field(min_length=1, max_length=32)
    stock_quantity: Decimal = Field(default=Decimal("0"), ge=0)
    min_stock: Decimal = Field(default=Decimal("0"), ge=0)
    purchase_price: Decimal = Field(default=Decimal("0"), ge=0)
    selling_price: Decimal = Field(default=Decimal("0"), ge=0)


class ProductUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    sku: str | None = None
    unit: str | None = None
    min_stock: Decimal | None = Field(default=None, ge=0)
    purchase_price: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal | None = Field(default=None, ge=0)
    archived: bool | None = None


class ProductOut(ORMModel):
    id: int
    name: str
    sku: str | None
    unit: str
    stock_quantity: Decimal
    min_stock: Decimal
    purchase_price_paise: int
    selling_price_paise: int
    archived: bool
    low_stock: bool = False
    created_at: datetime


class InventoryAdjustment(BaseModel):
    product_id: int
    quantity: Decimal
    operation: str = Field(pattern="^(stock_in|stock_out|adjustment)$")
    notes: str | None = None


class MovementOut(ORMModel):
    id: int
    product_id: int
    product_name: str | None = None
    movement_type: str
    quantity: Decimal
    unit: str
    stock_after: Decimal
    reference_type: str | None
    reference_id: int | None
    notes: str | None
    created_at: datetime


class OrderItemIn(BaseModel):
    product_id: int
    quantity: Decimal = Field(gt=0)
    unit: str | None = None


class OrderCreate(BaseModel):
    customer_id: int
    items: list[OrderItemIn] = Field(min_length=1)
    delivery_date: date | None = None
    notes: str | None = None
    status: str = "pending_confirmation"


class OrderUpdate(BaseModel):
    customer_id: int | None = None
    items: list[OrderItemIn] | None = None
    delivery_date: date | None = None
    notes: str | None = None
    status: str | None = None


class OrderItemOut(ORMModel):
    id: int
    product_id: int
    product_name: str
    quantity: Decimal
    unit: str
    unit_price_paise: int
    line_total_paise: int


class OrderOut(ORMModel):
    id: int
    order_number: str
    customer_id: int
    customer_name: str | None = None
    status: str
    payment_status: str
    order_date: date
    delivery_date: date | None
    notes: str | None
    total_paise: int
    inventory_deducted: bool
    items: list[OrderItemOut] = []
    created_at: datetime


class PaymentCreate(BaseModel):
    customer_id: int
    amount: Decimal = Field(gt=0)
    method: str = "cash"
    order_id: int | None = None
    notes: str | None = None
    paid_at: datetime | None = None


class PaymentOut(ORMModel):
    id: int
    customer_id: int
    customer_name: str | None = None
    order_id: int | None
    amount_paise: int
    method: str
    paid_at: datetime
    notes: str | None
    created_at: datetime


class ReminderCreate(BaseModel):
    reminder_type: str
    title: str
    message: str
    due_at: datetime
    related_type: str | None = None
    related_id: int | None = None


class ReminderUpdate(BaseModel):
    status: str | None = None
    title: str | None = None
    message: str | None = None
    due_at: datetime | None = None


class ReminderOut(ORMModel):
    id: int
    reminder_type: str
    title: str
    message: str
    due_at: datetime
    related_type: str | None
    related_id: int | None
    status: str
    created_at: datetime


class SettingsUpdate(BaseModel):
    language: str | None = None
    low_stock_alerts: bool | None = None
    timezone: str | None = None
    business_name: str | None = None
