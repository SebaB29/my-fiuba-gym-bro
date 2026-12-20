from datetime import date, datetime
from typing import List

from pydantic import BaseModel, Field, field_validator
from src.config.nutrition import WEIGHT_OBJECTIVE_ACTIVITIES, WEIGHT_RANGE_KG

# ====================== REQUESTS ====================== #


class UserObjectiveCreationDTO(BaseModel):
    activity: str
    target_weight: float = Field(gt=WEIGHT_RANGE_KG[0], le=WEIGHT_RANGE_KG[1], description="Peso objetivo en kg")
    end_date: date

    @field_validator("activity")
    @classmethod
    def _known_activity(cls, value: str) -> str:
        if value not in WEIGHT_OBJECTIVE_ACTIVITIES:
            raise ValueError(f"activity debe ser uno de: {', '.join(WEIGHT_OBJECTIVE_ACTIVITIES)}")
        return value


class UserObjectiveUpdateDTO(UserObjectiveCreationDTO):
    """Same fields as creation: the user can change the target and the end date."""


# ====================== RESPONSES ====================== #


class UserObjectiveResponseDTO(BaseModel):
    id: int
    activity: str
    unit_of_measurement: str = "kg"
    start_weight: float
    target_weight: float
    progress_kg: float  # kg gained or lost so far, from the calorie balance
    goal_kg: float  # total kg the objective asks for
    progress_percentage: float
    progress_calories: float  # accumulated calorie equivalent of progress_kg
    baseline_available: bool  # False when profile or weight data is missing for the calorie baseline
    start_date: datetime
    end_date: datetime


class UserObjectiveHistoryResponseDTO(BaseModel):
    id: int
    activity: str
    final_progress: float
    objective: float
    unit_of_measurement: str
    start_date: datetime
    end_date: datetime
    completion_percentage: float
    status: str
    created_at: datetime
