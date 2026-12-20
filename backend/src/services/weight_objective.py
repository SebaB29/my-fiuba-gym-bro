"""Weight objective rules. Pure functions, no database access."""

from datetime import date, datetime, time

from src.config.nutrition import OBJECTIVE_LOSS_WEIGHT, OBJECTIVE_GAIN_WEIGHT


def progress_percentage(start_weight: float, target_weight: float, current_weight: float) -> float:
    """How far the user is from the start weight toward the target, clamped to 0..100.

    Works for both directions: when losing, the target is below the start weight.
    """
    total_change = target_weight - start_weight
    if total_change == 0:
        return 100.0
    achieved_change = current_weight - start_weight
    return max(0.0, min(achieved_change / total_change * 100, 100.0))


def is_reached(start_weight: float, target_weight: float, current_weight: float) -> bool:
    return progress_percentage(start_weight, target_weight, current_weight) >= 100


def validate_target(activity: str, start_weight: float, target_weight: float) -> None:
    """Raise ValueError when the target contradicts the activity (for example, losing weight to a heavier target)."""
    if activity == OBJECTIVE_LOSS_WEIGHT and target_weight >= start_weight:
        raise ValueError("Para perder peso, el peso objetivo tiene que ser menor a tu peso actual")
    if activity == OBJECTIVE_GAIN_WEIGHT and target_weight <= start_weight:
        raise ValueError("Para ganar peso, el peso objetivo tiene que ser mayor a tu peso actual")


def end_of_day(day: date) -> datetime:
    """Objectives run until the end of the chosen day; the time of day is not tracked."""
    return datetime.combine(day, time(23, 59, 59))
