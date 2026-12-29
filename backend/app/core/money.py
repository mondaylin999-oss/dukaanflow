from decimal import Decimal, ROUND_HALF_UP


TWOPLACES = Decimal("0.01")


def to_paise(amount: Decimal | int | str | float) -> int:
    """Convert a rupee amount to integer paise using decimal-safe rounding."""
    value = Decimal(str(amount)).quantize(TWOPLACES, rounding=ROUND_HALF_UP)
    return int((value * 100).to_integral_value(rounding=ROUND_HALF_UP))


def from_paise(paise: int) -> Decimal:
    return (Decimal(paise) / Decimal(100)).quantize(TWOPLACES)


def format_inr(paise: int) -> str:
    rupees = from_paise(paise)
    return f"₹{rupees:,.2f}"


def line_total_paise(quantity: Decimal, unit_price_paise: int) -> int:
    total = (Decimal(str(quantity)) * Decimal(unit_price_paise)).quantize(
        Decimal("1"), rounding=ROUND_HALF_UP
    )
    return int(total)
