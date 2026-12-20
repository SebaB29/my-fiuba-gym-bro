from datetime import date, timedelta

import pytest

from src.config.nutrition import OBJECTIVE_GAIN_WEIGHT, OBJECTIVE_LOSS_WEIGHT
from src.services.weight_objective import (
    calculate_progress_kg,
    end_of_day,
    goal_kg,
    is_reached,
    net_calories_by_day,
    progress_percentage,
    validate_target,
)

D1 = date(2027, 1, 1)


def days(n):
    return [D1 + timedelta(days=i) for i in range(n)]


def test_goal_is_the_absolute_weight_change():
    assert goal_kg(80, 75) == 5
    assert goal_kg(60, 66) == 6


def test_progress_percentage_is_clamped():
    assert progress_percentage(1.45, 5) == pytest.approx(29)
    assert progress_percentage(9, 5) == 100
    assert progress_percentage(0, 0) == 100


def test_reached_only_when_progress_covers_goal():
    assert is_reached(5, 5)
    assert not is_reached(4.99, 5)


def test_net_calories_sum_intake_minus_burned_per_day_inside_window():
    intake = [(D1, 2000), (D1, 500), (D1 + timedelta(days=1), 1800), (D1 - timedelta(days=3), 9999)]
    burned = [(D1, 300)]
    net = net_calories_by_day(intake, burned, D1, D1)
    assert net == {D1: 2200}


def test_days_without_entries_are_not_counted():
    net = net_calories_by_day([(D1, 1500)], [], D1, D1 + timedelta(days=5))
    assert list(net.keys()) == [D1]


def test_losing_weight_adds_daily_deficit_against_baseline():
    # 11 days at 700 kcal below maintenance = 7700 kcal = 1 kg
    daily = {d: 1300 for d in days(11)}
    assert calculate_progress_kg(OBJECTIVE_LOSS_WEIGHT, 2000, daily) == 1.0


def test_losing_weight_surplus_never_makes_progress_negative():
    daily = {d: 2500 for d in days(3)}
    assert calculate_progress_kg(OBJECTIVE_LOSS_WEIGHT, 2000, daily) == 0


def test_gaining_weight_adds_daily_surplus_against_baseline():
    daily = {d: 2700 for d in days(11)}
    assert calculate_progress_kg(OBJECTIVE_GAIN_WEIGHT, 2000, daily) == 1.0


def test_gaining_weight_deficit_never_makes_progress_negative():
    daily = {d: 1500 for d in days(3)}
    assert calculate_progress_kg(OBJECTIVE_GAIN_WEIGHT, 2000, daily) == 0


def test_loss_days_offset_surplus_days_in_the_total():
    # +700 on one day and -300 on another: 400 kcal = 0.05 kg
    daily = {D1: 1300, D1 + timedelta(days=1): 2300}
    assert calculate_progress_kg(OBJECTIVE_LOSS_WEIGHT, 2000, daily) == 0.05


def test_loss_target_must_be_below_start_weight():
    with pytest.raises(ValueError):
        validate_target(OBJECTIVE_LOSS_WEIGHT, 80, 85)


def test_gain_target_must_be_above_start_weight():
    with pytest.raises(ValueError):
        validate_target(OBJECTIVE_GAIN_WEIGHT, 80, 75)


def test_valid_targets_pass_validation():
    validate_target(OBJECTIVE_LOSS_WEIGHT, 80, 75)
    validate_target(OBJECTIVE_GAIN_WEIGHT, 60, 65)


def test_end_of_day_keeps_the_whole_selected_day():
    assert end_of_day(date(2027, 3, 1)).isoformat() == "2027-03-01T23:59:59"
