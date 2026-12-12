
from decimal import Decimal, ROUND_HALF_UP

from app.services.message_parser import parse_message
from app.services.records import (
    save_one_rm,
    get_one_rm,
    get_history,
    create_pending_confirmation,
    get_pending_confirmation,
    delete_pending_confirmation,
    update_user_config,
    get_or_create_user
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

    if action == "list_exercises":
        from app.services.message_parser import EXERCISES
        lines = ["🏋️ EJERCICIOS DISPONIBLES\n"]

        for exercise in EXERCISES:
            lines.append(f"• {exercise}")

        lines.append("\nPara guardar un RM:")
        lines.append("rm snatch 80kg")

        return "\n".join(lines)

    if action == "calculate":
        record = get_one_rm(db, phone_number, parsed["exercise"])

        if not record:
            return (
                f"❌ No tienes un RM registrado para "
                f"{parsed['exercise']}.\n\n"
                f"Guárdalo con: rm {parsed['exercise']} 80kg"
            )

        user = get_or_create_user(db, phone_number)

        one_rm = Decimal(str(record.weight))

        # Convertir el RM a la unidad configurada por el usuario.
        if record.unit != user.unit:
            if record.unit == "kg" and user.unit == "lb":
                one_rm *= Decimal("2.20462262185")
            else:
                one_rm *= Decimal("0.45359237")

            one_rm = one_rm.quantize(
                Decimal("0.1"),
                rounding=ROUND_HALF_UP,
            )

        # Seleccionar el peso de la barra según configuración.
        if user.unit == "kg":
            bar_weight = (
                Decimal("20") if user.bar_type == "male"
                else Decimal("15")
            )
        else:
            bar_weight = (
                Decimal("45") if user.bar_type == "male"
                else Decimal("35")
            )

        percentage = Decimal(parsed["percentage"])

        target_weight = calculate_percentage(one_rm, percentage)

        calculation = calculate_plates(
            target_weight=target_weight,
            bar_weight=bar_weight,
            unit=user.unit,
        )

        return format_percentage_result(
            exercise=record.exercise,
            one_rm=one_rm,
            percentage=percentage,
            calculation=calculation,
            bar_weight=bar_weight,
            unit=user.unit,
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

        user = get_or_create_user(db, phone_number)

        one_rm = Decimal(str(record.weight))

        # Convertir el RM a la unidad configurada.
        if record.unit != user.unit:
            if record.unit == "kg" and user.unit == "lb":
                one_rm *= Decimal("2.20462262185")
            else:
                one_rm *= Decimal("0.45359237")

            one_rm = one_rm.quantize(
                Decimal("0.1"),
                rounding=ROUND_HALF_UP,
            )

        # Seleccionar la barra configurada.
        if user.unit == "kg":
            bar_weight = (
                Decimal("20") if user.bar_type == "male"
                else Decimal("15")
            )
        else:
            bar_weight = (
                Decimal("45") if user.bar_type == "male"
                else Decimal("35")
            )

        rows = generate_percentage_table(
            one_rm=one_rm,
            bar_weight=bar_weight,
            unit=user.unit,
        )

        lines = [
            f"🏋️ TABLA DE PORCENTAJES: {record.exercise.upper()}",
            f"RM: {one_rm:.2f} {user.unit}",
            f"Barra: {bar_weight} {user.unit}",
            "",
        ]

        for row in rows:
            plates = " + ".join(
                f"{plate:g}" for plate in row["plates_per_side"]
            ) or "Sin discos"

            if row["actual_weight"] is None:
                actual = "No disponible (menos que la barra)"
            else:
                actual = (
                    f"{row['actual_weight'].normalize():f} {user.unit}"
                )

            lines.append(
                f"{row['percentage']}% | "
                f"Objetivo: {row['target_weight'].normalize():f} {user.unit} | "
                f"Real: {actual}\n"
                f"Discos/lado: {plates} {user.unit}"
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
        user = get_or_create_user(db, phone_number)

        bar_weight = (
            "20 kg / 45 lb"
            if user.bar_type == "male"
            else "15 kg / 35 lb"
        )

        bar_name = (
            "hombre"
            if user.bar_type == "male"
            else "mujer"
        )

        return (
            "⚙️ TU CONFIGURACIÓN\n\n"
            f"Unidad: {user.unit}\n"
            f"Barra: {bar_name} ({bar_weight})\n"
            "Discos: infinitos\n"
            "Redondeo: sin superar el objetivo\n\n"
            "Para cambiar:\n"
            "config unidad kg\n"
            "config unidad lb\n"
            "config barra hombre\n"
            "config barra mujer"
        )

    if action == "set_unit":
        user = update_user_config(
            db,
            phone_number,
            unit=parsed["unit"],
        )
        return f"✅ Unidad actualizada a {user.unit}."


    if action == "set_bar":
        user = update_user_config(
            db,
            phone_number,
            bar_type=parsed["bar_type"],
        )

        bar_name = "hombre" if user.bar_type == "male" else "mujer"
        bar_weight = "20 kg / 45 lb" if user.bar_type == "male" else "15 kg / 35 lb"

        return (
            f"✅ Barra actualizada a {bar_name} "
            f"({bar_weight})."
        )

    return "No entendí el comando.\nEscribe 'menu' para ver las opciones."
