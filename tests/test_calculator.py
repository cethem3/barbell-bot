
from decimal import Decimal

from app.services.calculator import calculate_percentage


def test_calculate_85_percent():
    result = calculate_percentage(
        Decimal("100"),
        Decimal("85"),
    )

    assert result == Decimal("85.0")


def test_calculate_72_5_percent():
    result = calculate_percentage(
        Decimal("100"),
        Decimal("72.5"),
    )

    assert result == Decimal("72.5")
