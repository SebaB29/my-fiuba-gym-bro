"""Shared vocabulary for the calorie goal feature.

These values are used both by request validation (DTOs) and by the calorie
calculator, so they live in one place.
"""

SEX_MALE = "Masculino"
SEX_FEMALE = "Femenino"
SEX_OPTIONS = (SEX_MALE, SEX_FEMALE)

# Multipliers applied to basal metabolic rate (Harris-Benedict activity factors).
ACTIVITY_FACTORS: dict[str, float] = {
    "Sedentario": 1.2,
    "Ligero": 1.375,
    "Moderado": 1.55,
    "Intenso": 1.725,
    "Muy intenso": 1.9,
}

OBJECTIVE_LOSS = "Pérdida de peso"
OBJECTIVE_MAINTENANCE = "Mantenimiento"
OBJECTIVE_GAIN = "Ganancia de peso"

# Daily calorie adjustment applied on top of maintenance energy expenditure.
# Roughly -500 kcal/day is about 0.5 kg per week of loss; +400 is a moderate surplus.
OBJECTIVE_ADJUSTMENTS: dict[str, int] = {
    OBJECTIVE_LOSS: -500,
    OBJECTIVE_MAINTENANCE: 0,
    OBJECTIVE_GAIN: 400,
}

# Floors so a recommendation never drops to a clinically unsafe level.
MIN_DAILY_CALORIES: dict[str, int] = {
    SEX_FEMALE: 1200,
    SEX_MALE: 1500,
}

# Sanity bounds for body measurements, to reject typos before they reach the formula.
AGE_RANGE = (10, 100)
WEIGHT_RANGE_KG = (25.0, 300.0)
HEIGHT_RANGE_CM = (100.0, 250.0)

# Activities for body-weight objectives. The target is a weight in kg.
OBJECTIVE_LOSS_WEIGHT = "Perder peso"
OBJECTIVE_GAIN_WEIGHT = "Ganar peso"
WEIGHT_OBJECTIVE_ACTIVITIES = (OBJECTIVE_LOSS_WEIGHT, OBJECTIVE_GAIN_WEIGHT)
