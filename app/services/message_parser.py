
import re

EXERCISES = {
    "snatch",
    "clean & jerk",
    "clean and jerk",
    "back squat",
    "front squat",
    "deadlift",
    "jerk",
}


def parse_message(message: str) -> dict:
    text = message.strip().lower()

    if not text:
        return {"action": "unknown"}

    if text in {"menu", "ayuda", "help"}:
        return {"action": "menu"}

    if text == "config":
        return {"action": "config"}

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
