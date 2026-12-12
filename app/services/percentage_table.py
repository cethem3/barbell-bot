
from decimal import Decimal

from app.services.plates import calculate_plates


def generate_percentage_table(
    one_rm: Decimal,
    bar_weight: Decimal = Decimal("20"),
) -> list[dict]:
    if one_rm <= 0:
        raise ValueError("El 1RM debe ser mayor que cero.")

    rows = []

    for percentage in range(40, 121, 5):
        target_weight = (
            one_rm * Decimal(str(percentage)) / Decimal("100")
        ).quantize(Decimal("0.1"))

        calculation = calculate_plates(
            target_weight=target_weight,
            bar_weight=bar_weight,
        )

        rows.append({
            "percentage": percentage,
            "target_weight": target_weight,
            "actual_weight": calculation["actual_weight"],
            "plates_per_side": calculation["plates_per_side"],
            "exact": calculation["exact"],
        })

    return rows
