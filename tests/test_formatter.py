from decimal import Decimal

from app.services.calculator import calculate_percentage
from app.services.plates import calculate_plates
from app.services.formatter import format_percentage_result


def test_format_percentage_result():
    one_rm = Decimal("100")
    percentage = Decimal("85")

    target = calculate_percentage(one_rm, percentage)

    calculation = calculate_plates(
        target_weight=target,
        bar_weight=Decimal("20"),
    )

    result = format_percentage_result(
        exercise="snatch",
        one_rm=one_rm,
        percentage=percentage,
        calculation=calculation,
        bar_weight=Decimal("20"),
    )

    assert "SNATCH" in result
    assert "85% de 100 kg" in result
    assert "Peso real: 85 kg" in result
    assert "Discos por lado:" in result