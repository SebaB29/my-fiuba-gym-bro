from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, field_validator
from src.config.nutrition import OBJECTIVE_ADJUSTMENTS

# ====================== REQUESTS ====================== #


class UserDailyCaloriesGoalCreationDTO(BaseModel):
    """A goal entered manually by the user (no objective, no calculation)."""

    amount_of_calories: int
    date: datetime


class UserDailyCaloriesRecommendationRequestDTO(BaseModel):
    """Ask the server to calculate and store a goal for an objective."""

    objective: str
    date: date

    @field_validator("objective")
    @classmethod
    def _known_objective(cls, value: str) -> str:
        if value not in OBJECTIVE_ADJUSTMENTS:
            raise ValueError(f"objective debe ser uno de: {', '.join(OBJECTIVE_ADJUSTMENTS)}")
        return value


# ====================== RESPONSES ====================== #


class UserDailyCaloriesGoalReponseDTO(BaseModel):
    id: Optional[int]
    amount_of_calories: int
    date: datetime
    objective: Optional[str] = None


class UserDailyCaloriesSummaryDTO(BaseModel):
    date: date
    goal: Optional[int]
    consumed: float
    remaining: Optional[float]
    objective: Optional[str]
