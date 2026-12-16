"""Characterization and compatibility tests for the pricing refactor."""

from decimal import Decimal

import pytest

from legacy_pricing import calc
from legacy_pricing_refactored import calculate_final_price


@pytest.mark.parametrize(
    ("subtotal", "customer", "coupon", "expected"),
    (
        (100.0, "guest", None, 100.0),
        (100.0, "member", None, 95.0),
        (100.0, "premium", None, 90.0),
        (100.0, "guest", "SAVE10", 90.0),
        (100.0, "member", "SAVE10", 85.0),
        (600.0, "premium", "SAVE10", 450.0),
        (100.0, "guest", "FREE", 0.0),
        (500.0, "guest", None, 500.0),
        (501.0, "guest", None, 475.95),
    ),
)
def test_legacy_characterization(
    subtotal: float, customer: str, coupon: str | None, expected: float
) -> None:
    assert calc(subtotal, customer, coupon) == expected


@pytest.mark.parametrize(
    ("subtotal", "customer", "coupon", "expected"),
    (
        ("100.00", "guest", None, "100.00"),
        ("100.00", "member", None, "95.00"),
        ("100.00", "premium", None, "90.00"),
        ("100.00", "guest", "SAVE10", "90.00"),
        ("100.00", "member", "SAVE10", "85.00"),
        ("600.00", "premium", "SAVE10", "450.00"),
        ("100.00", "guest", "FREE", "0.00"),
        ("500.00", "guest", None, "500.00"),
        ("501.00", "guest", None, "475.95"),
        ("0.05", "guest", "FREE", "0.00"),
    ),
)
def test_refactored_pricing_rules(
    subtotal: str, customer: str, coupon: str | None, expected: str
) -> None:
    assert calculate_final_price(subtotal, customer, coupon) == Decimal(expected)


@pytest.mark.parametrize("subtotal", ("-1", "NaN", "Infinity", "not-money"))
def test_refactored_pricing_rejects_invalid_subtotals_even_with_free_coupon(
    subtotal: str,
) -> None:
    with pytest.raises(ValueError):
        calculate_final_price(subtotal, "guest", "FREE")


def test_refactored_rounds_half_up_for_currency() -> None:
    assert calculate_final_price("1.005", "guest") == Decimal("1.01")
