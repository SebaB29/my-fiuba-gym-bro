from datetime import date
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator
from src.config.nutrition import (
    ACTIVITY_FACTORS,
    HEIGHT_RANGE_CM,
    SEX_OPTIONS,
    WEIGHT_RANGE_KG,
)

# ====================== REQUESTS ====================== #


class UserProfileUpdateDTO(BaseModel):
    sex: Optional[str] = None
    birth_date: Optional[date] = None
    activity_level: Optional[str] = None

    @field_validator("sex")
    @classmethod
    def _known_sex(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in SEX_OPTIONS:
            raise ValueError(f"sex debe ser uno de: {', '.join(SEX_OPTIONS)}")
        return value

    @field_validator("activity_level")
    @classmethod
    def _known_activity(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in ACTIVITY_FACTORS:
            raise ValueError(f"activity_level debe ser uno de: {', '.join(ACTIVITY_FACTORS)}")
        return value


# ====================== RESPONSES ====================== #


class UserProfileResponseDTO(BaseModel):
    id: int
    sex: Optional[str]
    birth_date: Optional[date]
    activity_level: Optional[str]


class UserOnboardingDTO(BaseModel):
    """Everything the app needs before the user can use it: profile and first measurement."""

    sex: str
    birth_date: date
    weight: float = Field(gt=WEIGHT_RANGE_KG[0], le=WEIGHT_RANGE_KG[1], description="Peso en kg")
    height: float = Field(gt=HEIGHT_RANGE_CM[0], le=HEIGHT_RANGE_CM[1], description="Altura en cm")
    activity_level: str
    measured_on: date

    @field_validator("sex")
    @classmethod
    def _onboarding_sex(cls, value: str) -> str:
        if value not in SEX_OPTIONS:
            raise ValueError(f"sex debe ser uno de: {', '.join(SEX_OPTIONS)}")
        return value

    @field_validator("activity_level")
    @classmethod
    def _onboarding_activity(cls, value: str) -> str:
        if value not in ACTIVITY_FACTORS:
            raise ValueError(f"activity_level debe ser uno de: {', '.join(ACTIVITY_FACTORS)}")
        return value


class UserOnboardingStatusDTO(BaseModel):
    complete: bool
    missing: List[str]
