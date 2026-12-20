from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator
from src.config.nutrition import ACTIVITY_FACTORS, HEIGHT_RANGE_CM, WEIGHT_RANGE_KG

# ====================== REQUESTS ====================== #


class UserHealthDataCreationDTO(BaseModel):
    weight: float = Field(gt=WEIGHT_RANGE_KG[0], le=WEIGHT_RANGE_KG[1], description="Peso en kg")
    height: float = Field(gt=HEIGHT_RANGE_CM[0], le=HEIGHT_RANGE_CM[1], description="Altura en cm")
    date: datetime
    activity_level: Optional[str] = Field(
        default=None, description="Uno de: " + ", ".join(ACTIVITY_FACTORS)
    )

    @field_validator("activity_level")
    @classmethod
    def _known_activity_level(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in ACTIVITY_FACTORS:
            raise ValueError(f"activity_level debe ser uno de: {', '.join(ACTIVITY_FACTORS)}")
        return value


# ====================== RESPONSES ====================== #


class UserHealthDataReponseDTO(BaseModel):
    id: Optional[int]
    weight: float
    height: float
    date: datetime
    activity_level: Optional[str] = None


class UserWeightHistoryDTO(BaseModel):
    weight: float
    date: datetime
