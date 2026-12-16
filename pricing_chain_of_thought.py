"""Tiered order pricing implementation from a decomposed prompt."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENT = Decimal("0.01")


def _validate_inputs(units: int, unit_price: Decimal | str | int) -> Decimal:
    """Validate the quantity and convert a unit price to Decimal."""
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
    return price


def _discount_rate(units: int) -> Decimal:
    """Return the order-wide discount for a quantity tier."""
    if units <= 10:
        return Decimal("0")
    if units <= 50:
        return Decimal("0.10")
    if units <= 100:
        return Decimal("0.20")
    return Decimal("0.30")


def calculate_tiered_price(
    units: int, unit_price: Decimal | str | int
) -> Decimal:
    """Calculate the rounded total after applying the order's quantity discount."""
    price = _validate_inputs(units, unit_price)
    discount = _discount_rate(units)
    total = Decimal(units) * price * (Decimal("1") - discount)
    return total.quantize(CENT, rounding=ROUND_HALF_UP)
