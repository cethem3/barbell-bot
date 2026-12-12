
from decimal import Decimal


def format_weight(weight: Decimal) -> str:
    return f"{weight.normalize():f}"


def format_percentage_result(
    exercise: str,
    one_rm: Decimal,
    percentage: Decimal,
    calculation: dict,
    bar_weight: Decimal,
    unit: str = "kg",
) -> str:
    target = calculation["target_weight"]
    actual = calculation["actual_weight"]
    plates = calculation["plates_per_side"]

    plates_text = (
        " + ".join(format_weight(plate) for plate in plates) + f" {unit}"
        if plates
        else "Sin discos"
    )

    status = "Exacto" if calculation["exact"] else "Peso aproximado"

    return (
        f"🏋️ {exercise.upper()}\n\n"
        f"🎯 {format_weight(percentage)}% de "
        f"{format_weight(one_rm)} {unit}\n"
        f"Peso objetivo: {format_weight(target)} {unit}\n"
        f"Peso real: {format_weight(actual)} {unit}\n"
        f"Estado: {status}\n\n"
        f"📍 Barra: {format_weight(bar_weight)} {unit}\n"
        f"Discos por lado: {plates_text}"
    )
