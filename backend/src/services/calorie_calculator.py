"""Daily calorie goal calculation.

Pure functions only: no database or HTTP access, so the rules can be tested in
isolation. Uses the Mifflin-St Jeor equation for basal metabolic rate (BMR),
scales it by an activity factor to get total daily energy expenditure (TDEE),
and then adjusts it for the chosen objective.
"""

from datetime import date
from typing import Optional

from src.config.nutrition import (
    ACTIVITY_FACTORS,
    AGE_RANGE,
    HEIGHT_RANGE_CM,
    MIN_DAILY_CALORIES,
    OBJECTIVE_ADJUSTMENTS,
    SEX_FEMALE,
    SEX_MALE,
    SEX_OPTIONS,
    WEIGHT_RANGE_KG,
)


def age_on(birth_date: date, on: date) -> int:
    """Age in whole years on the given date."""
    years = on.year - birth_date.year
    if (on.month, on.day) < (birth_date.month, birth_date.day):
        years -= 1
    return years


def basal_metabolic_rate(sex: str, age: int, weight_kg: float, height_cm: float) -> float:
    """Mifflin-St Jeor basal metabolic rate in kcal/day."""
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if sex == SEX_MALE else base - 161


def _check_range(name: str, value: float, bounds: tuple[float, float]) -> None:
    low, high = bounds
    if not low <= value <= high:
        raise ValueError(f"{name} debe estar entre {low:g} y {high:g}")


def calculate_daily_calories(
    *,
    sex: Optional[str],
    age: Optional[int],
    weight_kg: float,
    height_cm: float,
    activity_level: Optional[str],
    objective: str,
) -> int:
    """Recommended daily calories for the given profile and objective.

    Raises ValueError with a user-facing message when the input is incomplete or
    out of range, so the caller can report it instead of guessing.
    """
    if sex not in SEX_OPTIONS:
        raise ValueError("Falta el sexo del usuario o no es válido")
    if age is None:
        raise ValueError("Falta la fecha de nacimiento del usuario")
    if activity_level not in ACTIVITY_FACTORS:
        raise ValueError("Falta el nivel de actividad o no es válido")
    if objective not in OBJECTIVE_ADJUSTMENTS:
        raise ValueError("El objetivo no es válido")

    _check_range("La edad", age, AGE_RANGE)
    _check_range("El peso", weight_kg, WEIGHT_RANGE_KG)
    _check_range("La altura", height_cm, HEIGHT_RANGE_CM)

    bmr = basal_metabolic_rate(sex, age, weight_kg, height_cm)
    maintenance = bmr * ACTIVITY_FACTORS[activity_level]
    target = maintenance + OBJECTIVE_ADJUSTMENTS[objective]

    return round(max(target, MIN_DAILY_CALORIES[sex]))

