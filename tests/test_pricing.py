"""Behavior-focused acceptance and invalid-input tests for pricing variants."""

from decimal import Decimal

import pytest

import pricing_chain_of_thought
import pricing_few_shot
import pricing_zero_shot


IMPLEMENTATIONS = (
    pricing_zero_shot.calculate_tiered_price,
    pricing_few_shot.calculate_tiered_price,
    pricing_chain_of_thought.calculate_tiered_price,
)


@pytest.mark.parametrize("implementation", IMPLEMENTATIONS)
@pytest.mark.parametrize(
    ("units", "unit_price", "expected"),
    (
        (0, "10.00", "0.00"),
        (10, "2.00", "20.00"),
        (11, "2.00", "19.80"),
        (50, "2.00", "90.00"),
        (51, "2.00", "81.60"),
        (100, "2.00", "160.00"),
        (101, "2.00", "141.40"),
        (1, "0.005", "0.01"),
        (1, "0.004", "0.00"),
    ),
)
def test_acceptance_cases(
    implementation, units: int, unit_price: str, expected: str
) -> None:
    assert implementation(units, unit_price) == Decimal(expected)


@pytest.mark.parametrize("implementation", IMPLEMENTATIONS)
@pytest.mark.parametrize("units", (-1, 1.5, True, "10"))
def test_rejects_invalid_units(implementation, units) -> None:
    with pytest.raises((TypeError, ValueError)):
        implementation(units, "1.00")


@pytest.mark.parametrize("implementation", IMPLEMENTATIONS)
@pytest.mark.parametrize("unit_price", (-1, "NaN", "Infinity", object()))
def test_rejects_invalid_unit_prices(implementation, unit_price) -> None:
    with pytest.raises((TypeError, ValueError)):
        implementation(10, unit_price)
