"""Representative original implementation used for legacy characterization."""


def calc(subtotal, customer, coupon=None):
    """Return the final price according to the original discount rules."""
    discount = 0
    if customer == "member":
        discount += 0.05
    elif customer == "premium":
        discount += 0.10
    if coupon == "SAVE10":
        discount += 0.10
    if subtotal > 500:
        discount += 0.05
    result = subtotal - subtotal * discount
    if coupon == "FREE":
        result = 0
    return round(result, 2)
