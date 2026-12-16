"""Tiered order pricing implementation from a few-shot prompt."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENT = Decimal("0.01")
ZERO = Decimal("0")
DISCOUNTS = (
    (10, ZERO),
    (50, Decimal("0.10")),
    (100, Decimal("0.20")),
)


def calculate_tiered_price(
    units: int, unit_price: Decimal | str | int
) -> Decimal:
    """Calculate the total using the discount for the entire order tier."""
    if isinstance(units, bool) or not isinstance(units, int):
        raise TypeError("units must be an integer")
    if units < 0:
        raise ValueError("units cannot be negative")

    try:
        price = Decimal(str(unit_price))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("unit_price must be numeric") from exc
    if not price.is_finite() or price < ZERO:
        raise ValueError("unit_price must be a finite, non-negative amount")

    discount = Decimal("0.30")
    for upper_bound, tier_discount in DISCOUNTS:
        if units <= upper_bound:
            discount = tier_discount
            break

    return (Decimal(units) * price * (Decimal("1") - discount)).quantize(
        CENT, rounding=ROUND_HALF_UP
    )
