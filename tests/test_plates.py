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