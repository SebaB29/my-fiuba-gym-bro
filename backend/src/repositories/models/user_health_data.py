from datetime import datetime

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import Base, BigInt, IntPK, Str
from .user import User


class UserHealthData(Base):
    __tablename__ = "user_health_data"

    id: Mapped[IntPK]

    user_id: Mapped[BigInt] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    weight: Mapped[float] = mapped_column()  # kg
    height: Mapped[float] = mapped_column()  # cm
    # Activity level at the time of this measurement (activity changes over time).
    activity_level: Mapped[Str | None] = mapped_column(nullable=True)
    date: Mapped[datetime] = mapped_column()  # this should be a date

    user: Mapped["User"] = relationship()
