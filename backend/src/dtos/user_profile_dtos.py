from datetime import date
from typing import Optional

from pydantic import BaseModel, field_validator
from src.config.nutrition import SEX_OPTIONS

# ====================== REQUESTS ====================== #


class UserProfileUpdateDTO(BaseModel):
    sex: Optional[str] = None
    birth_date: Optional[date] = None

    @field_validator("sex")
    @classmethod
    def _known_sex(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in SEX_OPTIONS:
            raise ValueError(f"sex debe ser uno de: {', '.join(SEX_OPTIONS)}")
        return value


# ====================== RESPONSES ====================== #


class UserProfileResponseDTO(BaseModel):
    id: int
    sex: Optional[str]
    birth_date: Optional[date]
