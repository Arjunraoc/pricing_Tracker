"""Typed, Decimal-based implementation of the characterized pricing rules."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


MEMBER_DISCOUNT = Decimal("0.05")
PREMIUM_DISCOUNT = Decimal("0.10")
COUPON_DISCOUNT = Decimal("0.10")
HIGH_VALUE_THRESHOLD = Decimal("500")
HIGH_VALUE_DISCOUNT = Decimal("0.05")
CENT = Decimal("0.01")


def calculate_final_price(
    subtotal: Decimal | str | float,
    customer_type: str,
    coupon: str | None = None,
) -> Decimal:
    """Calculate the final price using the legacy discount combination rules."""
    try:
        amount = Decimal(str(subtotal))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError("subtotal must be a finite, non-negative amount") from exc
    if not amount.is_finite() or amount < 0:
        raise ValueError("subtotal must be a finite, non-negative amount")

    if coupon == "FREE":
        return Decimal("0.00")

    discount = Decimal("0")
    if customer_type == "member":
        discount += MEMBER_DISCOUNT
    elif customer_type == "premium":
        discount += PREMIUM_DISCOUNT
    if coupon == "SAVE10":
        discount += COUPON_DISCOUNT
    if amount > HIGH_VALUE_THRESHOLD:
        discount += HIGH_VALUE_DISCOUNT

    final_price = amount * (Decimal("1") - discount)
    return final_price.quantize(CENT, rounding=ROUND_HALF_UP)
