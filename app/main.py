from decimal import Decimal, ROUND_HALF_UP

from fastapi import FastAPI, HTTPException
from fastapi import Depends
from pydantic import BaseModel, Field, field_validator, model_validator
from sqlalchemy.orm import Session

from app import models
from app.services.calculator import calculate_percentage
from app.services.plates import calculate_plates
from app.services.formatter import format_percentage_result
from app.services.message_handler import handle_message
from app.services.records import (
    save_one_rm,
    get_one_rm,
    get_history,
    get_or_create_user
)
from app.database import Base, engine
from app.database import get_db



Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Barbell Bot API",
    description="API para calcular porcentajes de 1RM y discos por lado.",
    version="0.1.0",
)



class CalculateRequest(BaseModel):
    exercise: str = Field(min_length=1)
    one_rm: Decimal = Field(gt=0)
    percentage: Decimal = Field(gt=0, le=100)
    unit: str = "kg"
    bar_weight: Decimal | None = None

    @field_validator("unit")
    @classmethod
    def validate_unit(cls, value):
        if value not in ("kg", "lb"):
            raise ValueError("La unidad debe ser kg o lb.")
        return value

    @model_validator(mode="after")
    def validate_bar_weight(self):
        if self.bar_weight is None:
            self.bar_weight = (
                Decimal("20") if self.unit == "kg"
                else Decimal("45")
            )

        valid_weights = (
            (Decimal("15"), Decimal("20"))
            if self.unit == "kg"
            else (Decimal("35"), Decimal("45"))
        )

        if self.bar_weight not in valid_weights:
            raise ValueError(
                f"La barra debe ser de {', '.join(map(str, valid_weights))} {self.unit}."
            )

        return self


class SaveRecordRequest(BaseModel):
    phone_number: str = Field(min_length=8, max_length=30)
    exercise: str = Field(min_length=1, max_length=50)
    weight: Decimal = Field(gt=0)
    unit: str = "kg"
    confirm: bool = False

    @field_validator("unit")
    @classmethod
    def validate_unit(cls, value):
        if value not in ("kg", "lb"):
            raise ValueError("La unidad debe ser kg o lb.")
        return value


class RecordResponse(BaseModel):
    exercise: str
    weight: Decimal
    unit: str

class SavedCalculateRequest(BaseModel):
    phone_number: str = Field(min_length=8, max_length=30)
    exercise: str = Field(min_length=1, max_length=50)
    percentage: Decimal = Field(gt=0, le=100)

class TestMessageRequest(BaseModel):
    phone_number: str = Field(min_length=8, max_length=30)
    message: str = Field(min_length=1, max_length=1000)


@app.get("/")
def root():
    return {
        "message": "Barbell Bot API funcionando",
        "version": "0.1.0",
    }


@app.get("/health")
def health():
    return {"status": "ok"}



@app.post("/calculate")
def calculate(request: CalculateRequest):
    try:
        target = calculate_percentage(
            request.one_rm,
            request.percentage,
        )

        calculation = calculate_plates(
            target_weight=target,
            bar_weight=request.bar_weight,
            unit=request.unit,
        )

        message = format_percentage_result(
            exercise=request.exercise,
            one_rm=request.one_rm,
            percentage=request.percentage,
            calculation=calculation,
            bar_weight=request.bar_weight,
            unit=request.unit,
        )

        return {
            "exercise": request.exercise,
            "one_rm": request.one_rm,
            "unit": request.unit,
            "percentage": request.percentage,
            "target_weight": target,
            "actual_weight": calculation["actual_weight"],
            "exact": calculation["exact"],
            "plates_per_side": calculation["plates_per_side"],
            "message": message,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error




@app.post("/calculate/saved")
def calculate_saved(
    payload: SavedCalculateRequest,
    db: Session = Depends(get_db),
):
    record = get_one_rm(
        db,
        payload.phone_number,
        payload.exercise,
    )

    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"No tienes un RM registrado para {payload.exercise}.",
        )

    user = get_or_create_user(db, payload.phone_number)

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

    try:
        target_weight = calculate_percentage(
            one_rm,
            payload.percentage,
        )

        calculation = calculate_plates(
            target_weight=target_weight,
            bar_weight=bar_weight,
            unit=user.unit,
        )

        message = format_percentage_result(
            exercise=record.exercise,
            one_rm=one_rm,
            percentage=payload.percentage,
            calculation=calculation,
            bar_weight=bar_weight,
            unit=user.unit,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error),
        ) from error

    return {
        "exercise": record.exercise,
        "one_rm": float(one_rm),
        "unit": user.unit,
        "percentage": float(payload.percentage),
        "target_weight": float(target_weight),
        "actual_weight": float(calculation["actual_weight"]),
        "exact": calculation["exact"],
        "plates_per_side": [
            float(plate)
            for plate in calculation["plates_per_side"]
        ],
        "message": message,
    }



@app.post("/records")
def create_record(
    payload: SaveRecordRequest,
    db: Session = Depends(get_db),
):
    existing_record = get_one_rm(
        db,
        payload.phone_number,
        payload.exercise,
    )

    if existing_record and not payload.confirm:
        return {
            "status": "confirmation_required",
            "message": (
                f"Ya existe un RM de {existing_record.weight} "
                f"{existing_record.unit} para {payload.exercise}. "
                "¿Quieres guardar un nuevo registro?"
            ),
            "existing_record": {
                "exercise": existing_record.exercise,
                "weight": float(existing_record.weight),
                "unit": existing_record.unit,
            },
        }

    record = save_one_rm(
        db=db,
        phone_number=payload.phone_number,
        exercise=payload.exercise,
        weight=payload.weight,
        unit=payload.unit,
    )

    return {
        "status": "saved",
        "message": "Nuevo RM guardado correctamente.",
        "exercise": record.exercise,
        "weight": float(record.weight),
        "unit": record.unit,
    }

@app.get("/records/{exercise}")
def read_record(
    exercise: str,
    phone_number: str,
    db: Session = Depends(get_db),
):
    record = get_one_rm(
        db=db,
        phone_number=phone_number,
        exercise=exercise,
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="No existe un RM registrado para este ejercicio.",
        )

    return {
        "exercise": record.exercise,
        "weight": record.weight,
        "unit": record.unit,
    }


@app.get("/history")
def read_history(
    phone_number: str,
    exercise: str | None = None,
    db: Session = Depends(get_db),
):
    records = get_history(
        db=db,
        phone_number=phone_number,
        exercise=exercise,
    )

    return [
        {
            "exercise": record.exercise,
            "weight": record.weight,
            "unit": record.unit,
            "created_at": record.created_at,
        }
        for record in records
    ]


@app.post("/webhook/test")
def test_webhook(
    payload: TestMessageRequest,
    db: Session = Depends(get_db),
):
    response = handle_message(
        message=payload.message,
        phone_number=payload.phone_number,
        db=db,
    )

    return {
        "status": "ok",
        "phone_number": payload.phone_number,
        "message_received": payload.message,
        "response": response,
    }