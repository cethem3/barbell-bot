
from decimal import Decimal

from app.services.percentage_table import generate_percentage_table


def test_percentage_table_has_17_rows():
    rows = generate_percentage_table(Decimal("80"))

    assert len(rows) == 17


def test_percentage_table_starts_at_40_and_ends_at_120():
    rows = generate_percentage_table(Decimal("80"))

    assert rows[0]["percentage"] == 40
    assert rows[-1]["percentage"] == 120


def test_percentage_table_uses_correct_percentages():
    rows = generate_percentage_table(Decimal("80"))

    percentages = [row["percentage"] for row in rows]

    assert percentages == list(range(40, 121, 5))


def test_percentage_table_calculates_correct_weights():
    rows = generate_percentage_table(Decimal("80"))

    assert rows[0]["target_weight"] == Decimal("32.0")
    assert rows[2]["target_weight"] == Decimal("40.0")
    assert rows[8]["target_weight"] == Decimal("64.0")
    assert rows[-1]["target_weight"] == Decimal("96.0")


def test_percentage_table_never_exceeds_target():
    rows = generate_percentage_table(Decimal("80"))

    for row in rows:
        assert row["actual_weight"] <= row["target_weight"]
