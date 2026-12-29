"""Deterministic rule-based extractor used only in labeled demo mode."""

from __future__ import annotations

import re
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from app.schemas.ai import ExtractedItem, ExtractionResult

PRODUCT_ALIASES = {
    "rice": "Rice",
    "chawal": "Rice",
    "चावल": "Rice",
    "wheat flour": "Wheat Flour",
    "atta": "Wheat Flour",
    "आटा": "Wheat Flour",
    "flour": "Wheat Flour",
    "onion": "Onions",
    "onions": "Onions",
    "pyaz": "Onions",
    "pyaaz": "Onions",
    "प्याज": "Onions",
    "potato": "Potatoes",
    "potatoes": "Potatoes",
    "aloo": "Potatoes",
    "आलू": "Potatoes",
    "milk": "Milk",
    "doodh": "Milk",
    "dudh": "Milk",
    "दूध": "Milk",
    "cooking oil": "Cooking Oil",
    "oil": "Cooking Oil",
    "tel": "Cooking Oil",
    "तेल": "Cooking Oil",
    "sugar": "Sugar",
    "chini": "Sugar",
    "cheeni": "Sugar",
    "चीनी": "Sugar",
}

UNIT_ALIASES = {
    "kg": "kg",
    "kgs": "kg",
    "kilogram": "kg",
    "kilograms": "kg",
    "kilo": "kg",
    "kilos": "kg",
    "किलो": "kg",
    "packet": "packet",
    "packets": "packet",
    "pkt": "packet",
    "pack": "packet",
    "packs": "packet",
    "पैकेट": "packet",
    "box": "box",
    "boxes": "box",
    "डिब्बा": "box",
    "litre": "litre",
    "liter": "litre",
    "litres": "litre",
    "liters": "litre",
    "l": "litre",
    "लीटर": "litre",
}

CUSTOMER_NAMES = ["Raj", "Priya", "Amit", "Neha"]
CUSTOMER_ALIASES = {
    "raj": "Raj",
    "राज": "Raj",
    "priya": "Priya",
    "प्रिया": "Priya",
    "amit": "Amit",
    "अमित": "Amit",
    "neha": "Neha",
    "नेहा": "Neha",
}

NUMBER_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "ek": 1,
    "do": 2,
    "teen": 3,
    "char": 4,
    "paanch": 5,
    "panch": 5,
}


def detect_language(text: str) -> str:
    has_devanagari = bool(re.search(r"[\u0900-\u097F]", text))
    has_latin = bool(re.search(r"[A-Za-z]", text))
    hindi_markers = ["kal", "aaj", "bhejo", "chawal", "rupaye", "rupay", "kitna", "udhaar"]
    has_hinglish = any(marker in text.lower() for marker in hindi_markers)
    if has_devanagari and has_latin:
        return "mixed"
    if has_devanagari:
        return "hi"
    if has_hinglish:
        return "mixed"
    return "en"


def _parse_number(raw: str) -> Decimal | None:
    cleaned = raw.replace(",", "").strip().lower()
    if cleaned in NUMBER_WORDS:
        return Decimal(NUMBER_WORDS[cleaned])
    try:
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def _resolve_date(text: str, today: date) -> date | None:
    lowered = text.lower()
    if re.search(r"\btomorrow\b|\bkal\b|कल", lowered):
        return today + timedelta(days=1)
    if re.search(r"\btoday\b|\baaj\b|आज", lowered):
        return today
    match = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
    if match:
        return date.fromisoformat(match.group(1))
    return None


def _find_customer(text: str) -> str | None:
    lowered = text.lower()
    for alias, canonical in CUSTOMER_ALIASES.items():
        if alias.isascii():
            if re.search(rf"\b{alias}\b", lowered):
                return canonical
        elif alias in text:
            return canonical
    for name in CUSTOMER_NAMES:
        if re.search(rf"\b{name}\b", text, re.IGNORECASE):
            return name
    match = re.search(r"(?:to|for|customer)\s+([A-Z][a-z]+)", text)
    if match:
        return match.group(1)
    match = re.search(r"([A-Za-z\u0900-\u097F]+)\s+(?:ne|ko|paid|ne\s+diye)", text, re.IGNORECASE)
    if match and match.group(1).lower() not in {"we", "i", "aaj", "kal"}:
        candidate = match.group(1)
        if candidate.lower() in {n.lower() for n in CUSTOMER_NAMES}:
            return candidate.title()
    return None


def _extract_items(text: str) -> list[ExtractedItem]:
    items: list[ExtractedItem] = []
    lowered = text.lower()
    # quantity + optional unit + product
    pattern = re.compile(
        r"(?P<qty>\d+(?:\.\d+)?|one|two|three|four|five|six|seven|eight|nine|ten|ek|do|teen|char|paanch|panch)"
        r"\s*(?:new\s+)?"
        r"(?P<unit>kg|kgs|kilograms?|kilos?|packets?|packs?|boxes?|box|litres?|liters?|l|किलो|पैकेट|डिब्बा|लीटर)?"
        r"\s*(?:of\s+)?"
        r"(?P<product>wheat flour|cooking oil|rice|chawal|atta|onions?|pyaaz|pyaz|potatoes?|aloo|milk|doodh|dudh|oil|tel|sugar|chini|cheeni|चावल|आटा|प्याज|आलू|दूध|तेल|चीनी)",
        re.IGNORECASE,
    )
    for match in pattern.finditer(text):
        qty = _parse_number(match.group("qty"))
        unit_raw = match.group("unit")
        unit = UNIT_ALIASES.get(unit_raw.lower(), unit_raw.lower()) if unit_raw else None
        product_raw = match.group("product").lower()
        product_name = PRODUCT_ALIASES.get(product_raw, match.group("product").title())
        items.append(ExtractedItem(product_name=product_name, quantity=qty, unit=unit))

    if items:
        return items

    # product mentioned without a clear quantity pattern
    for alias, canonical in PRODUCT_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", lowered) or alias in text:
            if not any(item.product_name == canonical for item in items):
                items.append(ExtractedItem(product_name=canonical, quantity=None, unit=None))
    return items


def _extract_amount(text: str) -> Decimal | None:
    match = re.search(
        r"(?:₹|rs\.?|inr|rupees?|rupaye|रुपये|रुपए)?\s*(\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?\s*(?:rupees?|rs\.?|inr|rupaye|रुपये)?",
        text,
        re.IGNORECASE,
    )
    if not match:
        return None
    # Avoid treating product quantities as money unless payment language is present
    return _parse_number(match.group(1))


def extract_demo(text: str, today: date | None = None) -> ExtractionResult:
    today = today or date.today()
    language = detect_language(text)
    lowered = text.lower()
    items = _extract_items(text)
    customer = _find_customer(text)
    delivery = _resolve_date(text, today)

    payment_words = ["paid", "payment", "diye", "de diya", "chukaya", "भुगतान", "दिए", "दिया"]
    inventory_words = ["received", "stock", "aaya", "aa gaya", "mila", "inventory", "packets of milk", "new packets"]
    stock_query = ["how much", "stock", "kitna", "available", "bacha", "स्टॉक"]
    balance_query = ["owe", "outstanding", "udhaar", "balance", "baaki", "बकाया", "उधार"]
    sales_query = ["sales", "sold", "bikri", "today's sale", "aaj ki sale"]
    pending_query = ["pending order", "pending orders", "baaki order"]
    low_stock_query = ["running low", "low stock", "kam stock", "कम स्टॉक"]

    intent = "unknown"
    if any(word in lowered for word in low_stock_query) and any(word in lowered for word in balance_query):
        intent = "low_stock_and_outstanding"
    elif any(word in lowered for word in payment_words) and _extract_amount(text) is not None:
        intent = "record_payment"
    elif any(word in lowered for word in ["received", "new packets", "stock in", "aaya", "aa gaya"]) or (
        "received" in lowered and items
    ):
        intent = "update_inventory"
    elif any(word in lowered for word in pending_query):
        intent = "list_pending_orders"
    elif any(word in lowered for word in sales_query):
        intent = "summarize_sales"
    elif any(word in lowered for word in balance_query):
        intent = "check_customer_balance"
    elif any(word in lowered for word in stock_query) and items:
        intent = "check_stock"
    elif items and (customer or re.search(r"\b(send|deliver|order|bhejo|bhej do|भेजो)\b", lowered)):
        intent = "create_order"
    elif items and customer:
        intent = "create_order"

    result = ExtractionResult(intent=intent, language=language, confidence=0.82)

    if intent == "create_order":
        result.customer_name = customer
        result.delivery_date = delivery
        result.items = items
        missing = []
        if not customer:
            missing.append("customer_name")
        if not items:
            missing.append("items")
        for item in items:
            if item.quantity is None:
                missing.append(f"quantity:{item.product_name}")
            if item.unit is None:
                missing.append(f"unit:{item.product_name}")
        if delivery is None:
            missing.append("delivery_date")
        result.missing_fields = missing
        if missing:
            result.clarification_required = True
            if any(field.startswith("unit:") for field in missing):
                product = next(field.split(":", 1)[1] for field in missing if field.startswith("unit:"))
                result.clarification_question = (
                    f"For {product}, do you mean kilograms, packets, or another unit?"
                )
            elif "customer_name" in missing:
                result.clarification_question = "Which customer is this order for?"
            elif "delivery_date" in missing:
                result.clarification_question = "When should this order be delivered?"
            else:
                result.clarification_question = "Please confirm the missing order details."
        result.confidence = 0.9 if not missing else 0.62

    elif intent == "update_inventory":
        item = items[0] if items else None
        result.product_name = item.product_name if item else None
        result.quantity = item.quantity if item else None
        result.unit = item.unit if item else None
        result.operation = "stock_increase"
        result.items = items
        missing = []
        if not result.product_name:
            missing.append("product_name")
        if result.quantity is None:
            missing.append("quantity")
        if result.unit is None:
            missing.append("unit")
        result.missing_fields = missing
        result.clarification_required = bool(missing)
        if "unit" in missing:
            result.clarification_question = "Which unit should I use for this stock update?"
        result.confidence = 0.88 if not missing else 0.6

    elif intent == "record_payment":
        result.customer_name = customer
        result.amount = _extract_amount(text)
        result.payment_method = "cash"
        if re.search(r"\bupi\b", lowered):
            result.payment_method = "upi"
        elif re.search(r"\bcard\b", lowered):
            result.payment_method = "card"
        missing = []
        if not customer:
            missing.append("customer_name")
        if result.amount is None:
            missing.append("amount")
        result.missing_fields = missing
        result.clarification_required = bool(missing)
        if missing:
            result.clarification_question = "Please confirm the customer and payment amount."
        result.confidence = 0.91 if not missing else 0.64

    elif intent == "check_stock":
        result.items = items
        result.product_name = items[0].product_name if items else None
        result.confidence = 0.86

    elif intent == "check_customer_balance":
        result.customer_name = customer
        result.confidence = 0.87

    elif intent in {"summarize_sales", "list_pending_orders", "low_stock_and_outstanding"}:
        result.confidence = 0.9

    else:
        result.clarification_required = True
        result.clarification_question = (
            "I could not tell whether this is an order, stock update, payment, or a question. "
            "Please rephrase with the customer, product, quantity, or amount."
        )
        result.missing_fields = ["intent"]
        result.confidence = 0.3

    return result
