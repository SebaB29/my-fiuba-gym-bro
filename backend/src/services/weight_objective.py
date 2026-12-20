"""Weight objective rules. Pure functions, no database access."""

from datetime import date, datetime, time
from typing import Iterable

from src.config.nutrition import OBJECTIVE_GAIN_WEIGHT, OBJECTIVE_LOSS_WEIGHT

ENERGY_PER_KG = 7700.0  # kcal equivalent of 1 kg of body weight


def goal_kg(start_weight: float, target_weight: float) -> float:
    """Total weight change the objective asks for, in kg."""
    return round(abs(target_weight - start_weight), 2)


def progress_percentage(progress_kg: float, goal: float) -> float:
    if goal <= 0:
        return 100.0
    return max(0.0, min(progress_kg / goal * 100, 100.0))


def is_reached(progress_kg: float, goal: float) -> bool:
    return goal > 0 and progress_kg >= goal


def net_calories_by_day(
    intake: Iterable[tuple[date, float]],
    burned: Iterable[tuple[date, float]],
    start: date,
    end: date,
) -> dict[date, float]:
    """Net calories (eaten minus burned) per day within [start, end].

    Only days with at least one entry are returned: a day with nothing logged
    says nothing about the user's intake.
    """
    net: dict[date, float] = {}
    for day, kcal in intake:
        if start <= day <= end:
            net[day] = net.get(day, 0.0) + kcal
    for day, kcal in burned:
        if start <= day <= end:
            net[day] = net.get(day, 0.0) - kcal
    return net


def calculate_progress_kg(activity: str, baseline: float, daily_net: dict[date, float]) -> float:
    """Kilograms gained or lost so far, from the daily balance against the baseline.

    Losing: each day's deficit (baseline - net) adds. Gaining: each day's surplus (net - baseline) adds.
    The total is floored at 0, so an opposite balance never counts as negative progress.
    """
    total = 0.0
    for net in daily_net.values():
        surplus = net - baseline
        total += -surplus if activity == OBJECTIVE_LOSS_WEIGHT else surplus
    return round(max(0.0, total / ENERGY_PER_KG), 2)


def validate_target(activity: str, start_weight: float, target_weight: float) -> None:
    """Raise ValueError when the target contradicts the activity."""
    if activity == OBJECTIVE_LOSS_WEIGHT and target_weight >= start_weight:
        raise ValueError("Para perder peso, el peso objetivo tiene que ser menor a tu peso actual")
    if activity == OBJECTIVE_GAIN_WEIGHT and target_weight <= start_weight:
        raise ValueError("Para ganar peso, el peso objetivo tiene que ser mayor a tu peso actual")


def end_of_day(day: date) -> datetime:
    """Objectives run until the end of the chosen day; the time of day is not tracked."""
    return datetime.combine(day, time(23, 59, 59))
