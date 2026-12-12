
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import OneRM, User
from app.models import PendingRMConfirmation


def get_or_create_user(
    db: Session,
    phone_number: str,
) -> User:
    user = db.scalar(
        select(User).where(User.phone_number == phone_number)
    )

    if user is None:
        user = User(phone_number=phone_number)
        db.add(user)
        db.commit()
        db.refresh(user)

    return user


def save_one_rm(
    db: Session,
    phone_number: str,
    exercise: str,
    weight: Decimal,
    unit: str = "kg",
) -> OneRM:
    if weight <= 0:
        raise ValueError("El 1RM debe ser mayor que cero.")

    exercise = exercise.strip().lower()
    unit = unit.strip().lower()

    if not exercise:
        raise ValueError("El ejercicio es obligatorio.")

    if unit not in ("kg", "lb"):
        raise ValueError("La unidad debe ser kg o lb.")

    user = get_or_create_user(db, phone_number)

    record = OneRM(
        user_id=user.id,
        exercise=exercise,
        weight=weight,
        unit=unit,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def update_user_config(
    db: Session,
    phone_number: str,
    unit: str | None = None,
    bar_type: str | None = None,
) -> User:
    user = get_or_create_user(db, phone_number)

    if unit is not None:
        unit = unit.strip().lower()

        if unit not in ("kg", "lb"):
            raise ValueError("La unidad debe ser kg o lb.")

        user.unit = unit

    if bar_type is not None:
        bar_type = bar_type.strip().lower()

        if bar_type not in ("male", "female"):
            raise ValueError("La barra debe ser male o female.")

        user.bar_type = bar_type

    db.commit()
    db.refresh(user)

    return user

def get_one_rm(
    db: Session,
    phone_number: str,
    exercise: str,
) -> OneRM | None:
    user = db.scalar(
        select(User).where(User.phone_number == phone_number)
    )

    if user is None:
        return None

    return db.scalar(
        select(OneRM)
        .where(
            OneRM.user_id == user.id,
            OneRM.exercise == exercise.strip().lower(),
        )
        .order_by(OneRM.created_at.desc(), OneRM.id.desc())
    )


def get_history(
    db: Session,
    phone_number: str,
    exercise: str | None = None,
) -> list[OneRM]:
    user = db.scalar(
        select(User).where(User.phone_number == phone_number)
    )

    if user is None:
        return []

    query = select(OneRM).where(OneRM.user_id == user.id)

    if exercise:
        query = query.where(
            OneRM.exercise == exercise.strip().lower()
        )

    return list(
        db.scalars(
            query.order_by(
                OneRM.created_at.desc(),
                OneRM.id.desc(),
            )
        ).all()
    )


def create_pending_confirmation(
    db,
    phone_number: str,
    exercise: str,
    weight: Decimal,
    unit: str,
):
    pending = db.query(PendingRMConfirmation).filter_by(
        phone_number=phone_number
    ).first()

    if pending:
        pending.exercise = exercise
        pending.weight = weight
        pending.unit = unit
    else:
        pending = PendingRMConfirmation(
            phone_number=phone_number,
            exercise=exercise,
            weight=weight,
            unit=unit,
        )
        db.add(pending)

    db.commit()
    db.refresh(pending)
    return pending


def get_pending_confirmation(db, phone_number: str):
    return db.query(PendingRMConfirmation).filter_by(
        phone_number=phone_number
    ).first()


def delete_pending_confirmation(db, phone_number: str):
    pending = get_pending_confirmation(db, phone_number)

    if pending:
        db.delete(pending)
        db.commit()
