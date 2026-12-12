
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app import models
from app.services.message_handler import handle_message
from app.services.records import get_history, get_or_create_user



def setup_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    return sessionmaker(bind=engine)()


PHONE = "56912345678"


def test_save_rm_without_existing_record():
    db = setup_db()

    response = handle_message("rm snatch 80kg", PHONE, db)

    history = get_history(db, PHONE, "snatch")

    assert "RM guardado" in response
    assert len(history) == 1
    assert history[0].weight == Decimal("80.00")

    db.close()


def test_existing_rm_requires_confirmation():
    db = setup_db()

    handle_message("rm snatch 80kg", PHONE, db)

    response = handle_message("rm snatch 85kg", PHONE, db)

    history = get_history(db, PHONE, "snatch")

    assert "¿Quieres guardar uno nuevo de 85 kg?" in response
    assert len(history) == 1

    db.close()


def test_confirm_rm_saves_new_record():
    db = setup_db()

    handle_message("rm snatch 80kg", PHONE, db)
    handle_message("rm snatch 85kg", PHONE, db)

    response = handle_message("si", PHONE, db)

    history = get_history(db, PHONE, "snatch")

    assert "RM guardado correctamente" in response
    assert len(history) == 2
    assert history[0].weight == Decimal("85.00")
    assert history[1].weight == Decimal("80.00")

    db.close()


def test_cancel_rm_keeps_history_unchanged():
    db = setup_db()

    handle_message("rm snatch 80kg", PHONE, db)
    handle_message("rm snatch 85kg", PHONE, db)

    response = handle_message("no", PHONE, db)

    history = get_history(db, PHONE, "snatch")

    assert "Guardado cancelado" in response
    assert len(history) == 1
    assert history[0].weight == Decimal("80.00")

    db.close()


def test_confirmation_is_removed_after_saving():
    db = setup_db()

    handle_message("rm snatch 80kg", PHONE, db)
    handle_message("rm snatch 85kg", PHONE, db)
    handle_message("si", PHONE, db)

    response = handle_message("si", PHONE, db)

    assert "No tienes ningún RM pendiente" in response

    db.close()


def test_percentage_table_with_saved_rm():
    db = setup_db()

    handle_message("rm snatch 80kg", PHONE, db)
    response = handle_message("tabla snatch", PHONE, db)

    assert "TABLA DE PORCENTAJES: SNATCH" in response
    assert "RM: 80.00 kg" in response
    assert "40% | Objetivo: 32 kg" in response
    assert "120% | Objetivo: 96 kg" in response
    assert "Discos/lado:" in response

    db.close()


def test_percentage_table_without_saved_rm():
    db = setup_db()

    response = handle_message("tabla deadlift", PHONE, db)

    assert "No tienes un RM registrado para deadlift" in response

    db.close()

def test_list_exercises():
    db = setup_db()

    response = handle_message("ejercicios", PHONE, db)

    expected_exercises = [
        "deadlift",
        "back squat",
        "front squat",
        "snatch",
        "clean",
        "jerk",
        "clean & jerk",
        "bench press",
    ]

    for exercise in expected_exercises:
        assert f"• {exercise}" in response

    assert "rm snatch 80kg" in response

    db.close()


def test_set_unit_kg():
    db = setup_db()
    response = handle_message("config unidad kg", PHONE, db)

    user = get_or_create_user(db, PHONE)

    assert "Unidad actualizada a kg" in response
    assert user.unit == "kg"
    db.close()


def test_set_unit_lb():
    db = setup_db()
    response = handle_message("config unidad lb", PHONE, db)

    user = get_or_create_user(db, PHONE)

    assert "Unidad actualizada a lb" in response
    assert user.unit == "lb"
    db.close()


def test_set_bar_hombre():
    db = setup_db()
    response = handle_message("config barra hombre", PHONE, db)

    user = get_or_create_user(db, PHONE)

    assert "Barra actualizada a hombre" in response
    assert user.bar_type == "male"
    db.close()


def test_set_bar_mujer():
    db = setup_db()
    response = handle_message("config barra mujer", PHONE, db)

    user = get_or_create_user(db, PHONE)

    assert "Barra actualizada a mujer" in response
    assert user.bar_type == "female"
    db.close()