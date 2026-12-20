from datetime import date, datetime

import pytest

from src.config.nutrition import OBJECTIVE_GAIN_WEIGHT, OBJECTIVE_LOSS_WEIGHT
from src.services.weight_objective import end_of_day, is_reached, progress_percentage, validate_target


def test_progress_when_losing_weight():
    # 80 -> 70 kg. At 75 kg we are halfway there.
    assert progress_percentage(80, 70, 75) == pytest.approx(50)


def test_progress_when_gaining_weight():
    # 60 -> 66 kg. At 63 kg we are halfway there.
    assert progress_percentage(60, 66, 63) == pytest.approx(50)


def test_progress_is_clamped_between_0_and_100():
    assert progress_percentage(80, 70, 85) == 0
    assert progress_percentage(80, 70, 65) == 100


def test_reached_when_current_weight_passes_target():
    assert is_reached(80, 70, 70)
    assert is_reached(80, 70, 69.5)
    assert not is_reached(80, 70, 71)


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
    end = end_of_day(date(2027, 3, 1))
    assert end == datetime(2027, 3, 1, 23, 59, 59)
