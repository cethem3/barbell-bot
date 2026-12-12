
from decimal import Decimal
from itertools import combinations_with_replacement


DEFAULT_PLATES = [
    Decimal("25"),
    Decimal("20"),
    Decimal("15"),
    Decimal("10"),
    Decimal("5"),
    Decimal("2.5"),
    Decimal("2"),
    Decimal("1.5"),
    Decimal("1"),
    Decimal("0.5")
]

DEFAULT_PLATES_LB = [
    Decimal("45"),
    Decimal("35"),
    Decimal("25"),
    Decimal("15"),
    Decimal("10"),
    Decimal("5"),
    Decimal("4"),
    Decimal("3"),
    Decimal("2"),
    Decimal("1"),
]


def calculate_plates(
    target_weight: Decimal,
    bar_weight: Decimal = Decimal("20"),
    available_plates: list[Decimal] | None = None,
    unit: str = "kg",
) -> dict:
    if target_weight <= 0 or bar_weight <= 0:
        raise ValueError("Los pesos deben ser mayores que cero.")

    if target_weight < bar_weight:
        raise ValueError("El objetivo no puede ser menor que la barra.")

    if unit not in ("kg", "lb"):
        raise ValueError("La unidad debe ser kg o lb.")

    default_plates = (
        DEFAULT_PLATES if unit == "kg" else DEFAULT_PLATES_LB
    )

    plates = sorted(
        available_plates if available_plates is not None else default_plates,
        reverse=True,
    )

    if any(plate <= 0 for plate in plates):
        raise ValueError("Los discos deben ser mayores que cero.")

    side_weight = (target_weight - bar_weight) / Decimal("2")

    best_combination = []
    best_weight = Decimal("0")

    def search(index, remaining, combination):
        nonlocal best_combination, best_weight

        used_weight = side_weight - remaining

        if used_weight > best_weight:
            best_weight = used_weight
            best_combination = combination.copy()

        if index >= len(plates):
            return

        plate = plates[index]
        max_count = int(remaining // plate)

        for count in range(max_count, -1, -1):
            used = plate * count

            search(
                index + 1,
                remaining - used,
                combination + [plate] * count,
            )

    search(0, side_weight, [])

    total_weight = bar_weight + best_weight * 2

    return {
        "target_weight": target_weight,
        "actual_weight": total_weight,
        "weight_per_side": best_weight,
        "plates_per_side": best_combination,
        "exact": total_weight == target_weight,
    }
