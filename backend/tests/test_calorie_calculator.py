from datetime import date

import pytest

from src.config.nutrition import (
    OBJECTIVE_GAIN,
    OBJECTIVE_LOSS,
    OBJECTIVE_MAINTENANCE,
    SEX_FEMALE,
    SEX_MALE,
)
from src.services.calorie_calculator import (
    age_on,
    basal_metabolic_rate,
    calculate_daily_calories,
)


def _profile(**overrides):
    base = dict(
        sex=SEX_MALE,
        age=30,
        weight_kg=70,
        height_cm=175,
        activity_level="Moderado",
        objective=OBJECTIVE_MAINTENANCE,
    )
    base.update(overrides)
    return base


# ---------- basal metabolic rate (Mifflin-St Jeor) ----------


def test_bmr_male_matches_reference_formula():
    # 10*70 + 6.25*175 - 5*30 + 5 = 1648.75
    assert basal_metabolic_rate(SEX_MALE, 30, 70, 175) == pytest.approx(1648.75)


def test_bmr_female_matches_reference_formula():
    # 10*60 + 6.25*165 - 5*25 - 161 = 1345.25
    assert basal_metabolic_rate(SEX_FEMALE, 25, 60, 165) == pytest.approx(1345.25)


# ---------- maintenance and objectives ----------


def test_maintenance_applies_activity_factor():
    # 1648.75 * 1.55 = 2555.56 -> 2556
    assert calculate_daily_calories(**_profile()) == 2556


def test_loss_subtracts_500_kcal():
    assert calculate_daily_calories(**_profile(objective=OBJECTIVE_LOSS)) == 2556 - 500


def test_gain_adds_400_kcal():
    assert calculate_daily_calories(**_profile(objective=OBJECTIVE_GAIN)) == 2556 + 400


def test_result_is_never_below_sex_specific_floor():
    # Small, older, sedentary woman who wants to lose weight: the raw target is
    # about 550 kcal, which must be raised to the floor for women (1200).
    result = calculate_daily_calories(
        sex=SEX_FEMALE,
        age=70,
        weight_kg=45,
        height_cm=150,
        activity_level="Sedentario",
        objective=OBJECTIVE_LOSS,
    )
    assert result == 1200


def test_male_floor_is_higher_than_female_floor():
    result = calculate_daily_calories(
        sex=SEX_MALE,
        age=80,
        weight_kg=50,
        height_cm=150,
        activity_level="Sedentario",
        objective=OBJECTIVE_LOSS,
    )
    assert result == 1500


def test_more_activity_means_more_calories():
    sedentary = calculate_daily_calories(**_profile(activity_level="Sedentario"))
    intense = calculate_daily_calories(**_profile(activity_level="Intenso"))
    assert intense > sedentary


# ---------- input validation ----------


@pytest.mark.parametrize(
    "overrides, message",
    [
        ({"sex": None}, "sexo"),
        ({"sex": "Otro"}, "sexo"),
        ({"age": None}, "fecha de nacimiento"),
        ({"age": 5}, "La edad"),
        ({"weight_kg": 10}, "El peso"),
        ({"height_cm": 300}, "La altura"),
        ({"activity_level": None}, "actividad"),
        ({"objective": "Definir"}, "objetivo"),
    ],
)
def test_invalid_or_missing_input_raises_user_facing_error(overrides, message):
    with pytest.raises(ValueError, match=message):
        calculate_daily_calories(**_profile(**overrides))


# ---------- age from birth date ----------


def test_age_before_birthday_this_year():
    assert age_on(date(1990, 12, 25), date(2026, 12, 20)) == 35


def test_age_on_birthday():
    assert age_on(date(1990, 12, 20), date(2026, 12, 20)) == 36
