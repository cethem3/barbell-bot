
from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.services.records import (
    get_history,
    get_one_rm,
    get_or_create_user,
    save_one_rm,
    update_user_config,
)

PHONE = "56912345678"


def setup_db():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    return sessionmaker(bind=engine)()


def test_save_and_get_one_rm():
    db = setup_db()

    save_one_rm(
        db=db,
        phone_number="56912345678",
        exercise="snatch",
        weight=Decimal("80"),
    )

    record = get_one_rm(
        db=db,
        phone_number="56912345678",
        exercise="snatch",
    )

    assert record is not None
    assert record.exercise == "snatch"
    assert record.weight == Decimal("80.00")
    assert record.unit == "kg"

    db.close()


def test_history_keeps_previous_records():
    db = setup_db()

    save_one_rm(
        db, "56912345678", "snatch", Decimal("75")
    )

    save_one_rm(
        db, "56912345678", "snatch", Decimal("80")
    )

    history = get_history(
        db=db,
        phone_number="56912345678",
        exercise="snatch",
    )

    assert len(history) == 2
    assert history[0].weight == Decimal("80.00")
    assert history[1].weight == Decimal("75.00")

    db.close()

def test_user_config_defaults():
    db = setup_db()

    user = get_or_create_user(db, PHONE)

    assert user.unit == "kg"
    assert user.bar_type == "male"

    db.close()


def test_update_user_unit():
    db = setup_db()

    user = update_user_config(db, PHONE, unit="lb")

    assert user.unit == "lb"
    assert user.bar_type == "male"

    db.close()


def test_update_user_bar_type():
    db = setup_db()

    user = update_user_config(db, PHONE, bar_type="female")

    assert user.unit == "kg"
    assert user.bar_type == "female"

    db.close()
