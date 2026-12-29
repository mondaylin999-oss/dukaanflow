from datetime import date
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


IntentName = Literal[
    "create_order",
    "update_inventory",
    "record_payment",
    "check_stock",
    "check_customer_balance",
    "summarize_sales",
    "list_pending_orders",
    "low_stock_and_outstanding",
    "unknown",
]


class ExtractedItem(BaseModel):
    product_name: str
    quantity: Decimal | None = None
    unit: str | None = None
    product_id: int | None = None
    available_stock: Decimal | None = None
    unit_price_paise: int | None = None
    matched: bool = False


class ExtractionResult(BaseModel):
    intent: IntentName = "unknown"
    customer_name: str | None = None
    customer_id: int | None = None
    delivery_date: date | None = None
    items: list[ExtractedItem] = Field(default_factory=list)
    product_name: str | None = None
    product_id: int | None = None
    quantity: Decimal | None = None
    unit: str | None = None
    operation: str | None = None
    amount: Decimal | None = None
    payment_method: str | None = None
    notes: str | None = None
    missing_fields: list[str] = Field(default_factory=list)
    clarification_required: bool = False
    clarification_question: str | None = None
    confidence: float = 0.0
    language: str = "en"

    @field_validator("confidence")
    @classmethod
    def clamp_confidence(cls, value: float) -> float:
        return max(0.0, min(1.0, value))


class AIMessageRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    conversation_id: int | None = None
    language: str | None = None


class AIConfirmRequest(BaseModel):
    conversation_id: int
    message_id: int
    extraction: ExtractionResult | None = None


class ExtractOrderRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000)
    language: str | None = None


class ConversationOut(BaseModel):
    id: int
    title: str
    created_at: Any
    message_count: int = 0
