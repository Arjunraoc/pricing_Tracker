"""Tiered order pricing implementation from a zero-shot prompt."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENT = Decimal("0.01")


def calculate_tiered_price(
    units: int, unit_price: Decimal | str | int
) -> Decimal:
    """Calculate an order total using the discount for its quantity tier."""
    if isinstance(units, bool) or not isinstance(units, int):
        raise TypeError("units must be an integer")
    if units < 0:
        raise ValueError("units cannot be negative")

    try:
        price = Decimal(str(unit_price))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("unit_price must be numeric") from exc
    if not price.is_finite() or price < 0:
        raise ValueError("unit_price must be a finite, non-negative amount")

    if units <= 10:
        discount = Decimal("0")
    elif units <= 50:
        discount = Decimal("0.10")
    elif units <= 100:
        discount = Decimal("0.20")
    else:
        discount = Decimal("0.30")

    subtotal = Decimal(units) * price
    total = subtotal * (Decimal("1") - discount)
    return total.quantize(CENT, rounding=ROUND_HALF_UP)
