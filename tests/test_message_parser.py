
from app.services.message_parser import parse_message


def test_parse_menu():
    assert parse_message("menu") == {"action": "menu"}


def test_parse_save_rm():
    result = parse_message("rm snatch 80kg")

    assert result == {
        "action": "save_rm",
        "exercise": "snatch",
        "weight": "80",
        "unit": "kg",
    }


def test_parse_calculate_percentage():
    result = parse_message("snatch 85%")

    assert result == {
        "action": "calculate",
        "exercise": "snatch",
        "percentage": "85",
    }


def test_parse_exercise_without_percentage():
    result = parse_message("snatch")

    assert result == {
        "action": "calculate",
        "exercise": "snatch",
        "percentage": "100",
    }


def test_parse_history():
    result = parse_message("historial snatch")

    assert result == {
        "action": "history",
        "exercise": "snatch",
    }


def test_parse_decimal_percentage():
    result = parse_message("snatch 72,5%")

    assert result == {
        "action": "calculate",
        "exercise": "snatch",
        "percentage": "72.5",
    }


def test_parse_unknown_message():
    assert parse_message("hola mundo") == {"action": "unknown"}


def test_parse_percentage_table():
    result = parse_message("tabla snatch")

    assert result == {
        "action": "percentage_table",
        "exercise": "snatch",
    }


def test_parse_percentage_table_with_compound_exercise():
    result = parse_message("tabla clean & jerk")

    assert result == {
        "action": "percentage_table",
        "exercise": "clean & jerk",
    }