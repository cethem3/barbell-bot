
import re

EXERCISES = {
    "snatch",
    "clean & jerk",
    "jerk",
    "clean",
    "back squat",
    "front squat",
    "deadlift",
    "bench press"
}


def parse_message(message: str) -> dict:
    text = message.strip().lower()

    if not text:
        return {"action": "unknown"}

    if text in {"menu", "ayuda", "help"}:
        return {"action": "menu"}

    if text in ("ejercicios", "lista ejercicios"):
        return {"action": "list_exercises"}

    if text == "config":
        return {"action": "config"}

    unit_match = re.fullmatch(r"config\s+unidad\s+(kg|lb)", text)
    if unit_match:
        return {
            "action": "set_unit",
            "unit": unit_match.group(1),
        }

    bar_match = re.fullmatch(r"config\s+barra\s+(hombre|mujer)", text)
    if bar_match:
        return {
            "action": "set_bar",
            "bar_type": "male" if bar_match.group(1) == "hombre" else "female",
        }

    if text in {"si", "sí", "s"}:
        return {"action": "confirm_rm"}

    if text in {"no", "n"}:
        return {"action": "cancel_rm"}

    if text == "rm":
        return {"action": "list_records"}

    table_match = re.fullmatch(r"tabla\s+(.+)", text)
    if table_match:
        return {
            "action": "percentage_table",
            "exercise": table_match.group(1).strip(),
        }

    history_match = re.fullmatch(
        r"historial\s+(.+)",
        text,
    )

    if history_match:
        return {
            "action": "history",
            "exercise": history_match.group(1).strip(),
        }

    save_match = re.fullmatch(
        r"rm\s+(.+?)\s+(\d+(?:[.,]\d+)?)\s*(kg|lb)",
        text,
    )

    if save_match:
        return {
            "action": "save_rm",
            "exercise": save_match.group(1).strip(),
            "weight": save_match.group(2).replace(",", "."),
            "unit": save_match.group(3),
        }

    percentage_match = re.fullmatch(
        r"(.+?)\s+(\d+(?:[.,]\d+)?)\s*%",
        text,
    )

    if percentage_match:
        return {
            "action": "calculate",
            "exercise": percentage_match.group(1).strip(),
            "percentage": percentage_match.group(2).replace(",", "."),
        }

    if text in EXERCISES:
        return {
            "action": "calculate",
            "exercise": text,
            "percentage": "100",
        }

    return {"action": "unknown"}
