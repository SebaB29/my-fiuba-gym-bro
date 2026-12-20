from datetime import date
from typing import List

from sqlalchemy import Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.services.passwords import verify_password

from .base_model import Base, IntPK, Str
from .diet import Diet
from .routine import Routine


class User(Base):
    __tablename__ = "users"

    id: Mapped[IntPK]
    username: Mapped[Str] = mapped_column(unique=True)
    email: Mapped[Str] = mapped_column(unique=True)
    password: Mapped[Str]
    name: Mapped[Str]
    surname: Mapped[Str]
    # Used to estimate basal metabolic rate. Optional until the user fills them in.
    sex: Mapped[Str | None] = mapped_column(nullable=True)  # 'Masculino' | 'Femenino'
    birth_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Describes the user's usual activity, so it lives with the profile, not with each measurement.
    activity_level: Mapped[Str | None] = mapped_column(nullable=True)

    diets: Mapped[List["Diet"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    routines: Mapped[List["Routine"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )

    def check_password(self, password: str) -> bool:
        valid, _ = verify_password(self.password, password)
        return valid
