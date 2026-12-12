from decimal import Decimal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.services.calculator import calculate_percentage
from app.services.plates import calculate_plates
from app.services.formatter import format_percentage_result


app = FastAPI(
    title="Barbell Bot API",
    description="API para calcular porcentajes de 1RM y discos por lado.",
    version="0.1.0",
)


class CalculateRequest(BaseModel):
    exercise: str = Field(min_length=1)
    one_rm: Decimal = Field(gt=0)
    percentage: Decimal = Field(gt=0, le=100)
    bar_weight: Decimal = Decimal("20")

    @field_validator("bar_weight")
    @classmethod
    def validate_bar_weight(cls, value):
        if value not in (Decimal("15"), Decimal("20")):
            raise ValueError("La barra debe ser de 15 o 20 kg.")
        return value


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
        )

        message = format_percentage_result(
            exercise=request.exercise,
            one_rm=request.one_rm,
            percentage=request.percentage,
            calculation=calculation,
            bar_weight=request.bar_weight,
        )

        return {
            "exercise": request.exercise,
            "one_rm": request.one_rm,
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
