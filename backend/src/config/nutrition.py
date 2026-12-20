"""Shared vocabulary for nutrition and objective rules.

Used by request validation (DTOs) and by the calculators, so each value lives in
one place. The frontend mirrors these values in frontend/src/utils/nutrition.ts
and frontend/src/utils/objectives.ts.
"""

SEX_MALE = "Masculino"
SEX_FEMALE = "Femenino"
SEX_OPTIONS = (SEX_MALE, SEX_FEMALE)

# Multipliers applied to basal metabolic rate to estimate maintenance calories.
ACTIVITY_FACTORS: dict[str, float] = {
    "Sedentario": 1.2,
    "Ligero": 1.375,
    "Moderado": 1.55,
    "Intenso": 1.725,
    "Muy intenso": 1.9,
}

# Sanity bounds for body measurements, to reject typos before they reach the formula.
AGE_RANGE = (10, 100)
WEIGHT_RANGE_KG = (25.0, 300.0)
HEIGHT_RANGE_CM = (100.0, 250.0)

# Activities for body-weight objectives. The target is a weight in kg.
OBJECTIVE_LOSS_WEIGHT = "Perder peso"
OBJECTIVE_GAIN_WEIGHT = "Ganar peso"
WEIGHT_OBJECTIVE_ACTIVITIES = (OBJECTIVE_LOSS_WEIGHT, OBJECTIVE_GAIN_WEIGHT)
