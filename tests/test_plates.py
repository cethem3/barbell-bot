import pytest
from decimal import Decimal

from app.services.plates import calculate_plates


def test_exact_plate_calculation():
    result = calculate_plates(
        target_weight=Decimal("100"),
        bar_weight=Decimal("20"),
    )

    assert result["actual_weight"] == Decimal("100")
    assert result["exact"] is True
    assert result["weight_per_side"] == Decimal("40")


def test_exact_weight_with_half_kilo_plates():
    result = calculate_plates(
        target_weight=Decimal("100"),
        bar_weight=Decimal("20"),
    )

    assert result["actual_weight"] == Decimal("100")
    assert result["exact"] is True
    assert result["weight_per_side"] == Decimal("40")
    assert result["plates_per_side"] == [
        Decimal("25"),
        Decimal("15"),
        
    ]

def test_85_kg_plate_calculation():
    result = calculate_plates(
        target_weight=Decimal("85"),
        bar_weight=Decimal("20"),
    )

    assert result["actual_weight"] == Decimal("85")
    assert result["exact"] is True
    assert result["weight_per_side"] == Decimal("32.5")
    assert result["plates_per_side"] == [
        Decimal("25"),
        Decimal("5"),
        Decimal("2.5"),
    ]

def test_calculate_plates_lb():
    result = calculate_plates(
        target_weight=Decimal("135"),
        bar_weight=Decimal("45"),
        unit="lb",
    )

    assert result["actual_weight"] == Decimal("135")
    assert result["weight_per_side"] == Decimal("45")
    assert result["plates_per_side"] == [
        Decimal("45")
    ]
    assert result["exact"] is True


def test_calculate_plates_lb_with_custom_inventory():
    result = calculate_plates(
        target_weight=Decimal("65"),
        bar_weight=Decimal("45"),
        available_plates=[
            Decimal("10"),
            Decimal("5"),
        ],
        unit="lb",
    )

    assert result["actual_weight"] == Decimal("65")
    assert result["plates_per_side"] == [
        Decimal("10")
    ]


def test_calculate_plates_invalid_unit():
    with pytest.raises(ValueError, match="La unidad debe ser kg o lb"):
        calculate_plates(
            target_weight=Decimal("100"),
            unit="oz",
        )