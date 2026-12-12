from decimal import Decimal


def format_weight(weight: Decimal) -> str:
    return f"{weight.normalize():f}"


def format_percentage_result(
    exercise: str,
    one_rm: Decimal,
    percentage: Decimal,
    calculation: dict,
    bar_weight: Decimal,
) -> str:
    target = calculation["target_weight"]
    actual = calculation["actual_weight"]

    plates = calculation["plates_per_side"]

    plates_text = (
        " + ".join(format_weight(plate) for plate in plates) + " kg"
        if plates
        else "Sin discos"
    )

    status = "Exacto" if calculation["exact"] else "Peso aproximado"

    return (
        f"🏋️ {exercise.upper()}\n\n"
        f"🎯 {format_weight(percentage)}% de "
        f"{format_weight(one_rm)} kg\n"
        f"Peso objetivo: {format_weight(target)} kg\n"
        f"Peso real: {format_weight(actual)} kg\n"
        f"Estado: {status}\n\n"
        f"📍 Barra: {format_weight(bar_weight)} kg\n"
        f"Discos por lado: {plates_text}"
    )