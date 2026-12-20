from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field
from src.config.nutrition import HEIGHT_RANGE_CM, WEIGHT_RANGE_KG

# ====================== REQUESTS ====================== #


class UserHealthDataCreationDTO(BaseModel):
    weight: float = Field(gt=WEIGHT_RANGE_KG[0], le=WEIGHT_RANGE_KG[1], description="Peso en kg")
    height: float = Field(gt=HEIGHT_RANGE_CM[0], le=HEIGHT_RANGE_CM[1], description="Altura en cm")
    date: datetime


# ====================== RESPONSES ====================== #


class UserHealthDataReponseDTO(BaseModel):
    id: Optional[int]
    weight: float
    height: float
    date: datetime


class UserWeightHistoryDTO(BaseModel):
    weight: float
    date: datetime
