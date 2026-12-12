
from decimal import Decimal

from app.services.message_parser import parse_message
from app.services.records import (
    save_one_rm,
    get_one_rm,
    get_history,
    create_pending_confirmation,
    get_pending_confirmation,
    delete_pending_confirmation,
)
from app.services.calculator import calculate_percentage
from app.services.plates import calculate_plates
from app.services.formatter import format_percentage_result
from app.services.percentage_table import generate_percentage_table


def handle_message(message: str, phone_number: str, db) -> str:
    parsed = parse_message(message)
    action = parsed["action"]

    pending = get_pending_confirmation(db, phone_number)

    if action == "confirm_rm":
        if not pending:
            return "No tienes ningún RM pendiente de confirmación."

        record = save_one_rm(
            db=db,
            phone_number=phone_number,
            exercise=pending.exercise,
            weight=Decimal(str(pending.weight)),
            unit=pending.unit,
        )

        delete_pending_confirmation(db, phone_number)

        return (
            f"✅ RM guardado correctamente.\n\n"
            f"🏋️ {record.exercise.upper()}\n"
            f"Peso: {record.weight} {record.unit}"
        )

    if action == "cancel_rm":
        if not pending:
            return "No tienes ningún RM pendiente de confirmación."

        delete_pending_confirmation(db, phone_number)
        return "❌ Guardado cancelado. Tu historial no fue modificado."

    if action == "save_rm":
        exercise = parsed["exercise"]
        weight = Decimal(parsed["weight"])
        unit = parsed["unit"]

        existing = get_one_rm(db, phone_number, exercise)

        if existing:
            create_pending_confirmation(
                db=db,
                phone_number=phone_number,
                exercise=exercise,
                weight=weight,
                unit=unit,
            )

            return (
                f"⚠️ Ya tienes un RM registrado para {exercise}:\n"
                f"{existing.weight} {existing.unit}\n\n"
                f"¿Quieres guardar uno nuevo de {weight} {unit}?\n\n"
                f"Responde SI para confirmar o NO para cancelar."
            )

        record = save_one_rm(
            db=db,
            phone_number=phone_number,
            exercise=exercise,
            weight=weight,
            unit=unit,
        )

        return (
            f"✅ RM guardado\n\n"
            f"🏋️ {record.exercise.upper()}\n"
            f"Peso: {record.weight} {record.unit}"
        )

    if action == "menu":
        return (
            "🏋️ BARBELL BOT\n\n"
            "Comandos disponibles:\n"
            "• rm snatch 80kg - Guardar RM\n"
            "• snatch - Consultar 100%\n"
            "• snatch 85% - Calcular porcentaje\n"
            "• historial snatch - Ver historial\n"
            "• rm - Consultar tus RM\n"
            "• config - Configuración"
        )

    if action == "calculate":
        record = get_one_rm(db, phone_number, parsed["exercise"])

        if not record:
            return (
                f"❌ No tienes un RM registrado para "
                f"{parsed['exercise']}.\n\n"
                f"Guárdalo con: rm {parsed['exercise']} 80kg"
            )

        if record.unit != "kg":
            return "Por ahora, los cálculos requieren un RM en kg."

        percentage = Decimal(parsed["percentage"])

        target_weight = calculate_percentage(
            Decimal(str(record.weight)),
            percentage,
        )

        calculation = calculate_plates(target_weight)

        return format_percentage_result(
            exercise=record.exercise,
            one_rm=Decimal(str(record.weight)),
            percentage=percentage,
            calculation=calculation,
            bar_weight=Decimal("20"),
        )

    if action == "history":
        records = get_history(db, phone_number, parsed["exercise"])

        if not records:
            return "No tienes registros para ese ejercicio."

        lines = [f"🏋️ HISTORIAL {parsed['exercise'].upper()}\n"]

        for record in records[:10]:
            lines.append(f"• {record.weight} {record.unit}")

        return "\n".join(lines)

    
    if action == "percentage_table":
        record = get_one_rm(
            db,
            phone_number,
            parsed["exercise"],
        )

        if not record:
            return (
                f"No tienes un RM registrado para "
                f"{parsed['exercise']}."
            )

        if record.unit != "kg":
            return (
                "Por ahora, la tabla de porcentajes "
                "requiere un RM registrado en kg."
            )

        rows = generate_percentage_table(
            one_rm=Decimal(str(record.weight)),
        )

        lines = [
            f"🏋️ TABLA DE PORCENTAJES: {record.exercise.upper()}",
            f"RM: {record.weight} kg",
            "",
        ]

        for row in rows:
            plates = " + ".join(
                f"{plate:g}" for plate in row["plates_per_side"]
            ) or "Sin discos"

            lines.append(
                f"{row['percentage']}% | "
                f"Objetivo: {row['target_weight'].normalize():f} kg | "
                f"Real: {row['actual_weight'].normalize():f} kg\n"
                f"Discos/lado: {plates} kg"
            )

        return "\n".join(lines)


    if action == "list_records":
        records = get_history(db, phone_number)

        if not records:
            return "Todavía no tienes RM registrados."

        lines = ["🏋️ TUS RM REGISTRADOS\n"]
        latest = {}

        for record in records:
            if record.exercise not in latest:
                latest[record.exercise] = record

        for exercise, record in latest.items():
            lines.append(f"• {exercise.upper()}: {record.weight} {record.unit}")

        return "\n".join(lines)

    if action == "config":
        return (
            "⚙️ CONFIGURACIÓN\n\n"
            "Unidad: kg\n"
            "Barra: 20 kg\n"
            "Discos: infinitos\n"
            "Redondeo: peso más cercano sin superar el objetivo"
        )

    return "No entendí el comando.\nEscribe 'menu' para ver las opciones."
