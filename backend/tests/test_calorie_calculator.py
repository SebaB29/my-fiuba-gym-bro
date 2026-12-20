from datetime import date

import pytest

from src.config.nutrition import SEX_FEMALE, SEX_MALE
from src.services.calorie_calculator import (
    age_on,
    basal_metabolic_rate,
    maintenance_calories,
)


def _profile(**overrides):
    base = dict(
        sex=SEX_MALE,
        age=30,
        weight_kg=70,
        height_cm=175,
        activity_level="Moderado",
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


# ---------- maintenance ----------


def test_maintenance_applies_activity_factor():
    # 1648.75 * 1.55 = 2555.56 -> 2556
    assert maintenance_calories(**_profile()) == 2556


def test_more_activity_means_more_calories():
    sedentary = maintenance_calories(**_profile(activity_level="Sedentario"))
    intense = maintenance_calories(**_profile(activity_level="Intenso"))
    assert intense > sedentary


def test_female_profile_needs_fewer_calories_than_male_with_same_stats():
    male = maintenance_calories(**_profile(sex=SEX_MALE))
    female = maintenance_calories(**_profile(sex=SEX_FEMALE))
    assert female < male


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
    ],
)
def test_invalid_or_missing_input_raises_user_facing_error(overrides, message):
    with pytest.raises(ValueError, match=message):
        maintenance_calories(**_profile(**overrides))


# ---------- age from birth date ----------


def test_age_before_birthday_this_year():
    assert age_on(date(1990, 12, 25), date(2026, 12, 20)) == 35


def test_age_on_birthday():
    assert age_on(date(1990, 12, 20), date(2026, 12, 20)) == 36
