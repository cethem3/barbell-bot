
from decimal import Decimal, ROUND_HALF_UP


def calculate_percentage(
    one_rm: Decimal,
    percentage: Decimal,
) -> Decimal:
    """Calcula un porcentaje de un 1RM."""
    if one_rm <= 0:
        raise ValueError("El 1RM debe ser mayor que cero.")

    if percentage <= 0 or percentage > 100:
        raise ValueError("El porcentaje debe estar entre 0 y 100.")

    return (one_rm * percentage / Decimal("100")).quantize(
        Decimal("0.1"),
        rounding=ROUND_HALF_UP,
    )
