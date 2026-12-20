from datetime import datetime
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base_model import Base, BigInt, IntPK, Str
from .user import User


class UserObjective(Base):
    """A body-weight objective: reach `objective` kg (target weight) by `end_date`."""

    __tablename__ = "user_objective_data"

    id: Mapped[IntPK]

    user_id: Mapped[BigInt] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    activity: Mapped[Str] = mapped_column()
    start_weight: Mapped[float] = mapped_column()
    objective: Mapped[float] = mapped_column()  # target weight, kg
    current_progress: Mapped[float] = mapped_column(default=0)  # kg gained/lost so far, recalculated from logs
    unit_of_measurement: Mapped[Str] = mapped_column()  # always "kg"
    start_date: Mapped[datetime] = mapped_column()
    end_date: Mapped[datetime] = mapped_column()

    user: Mapped["User"] = relationship()


class UserObjectiveHistory(Base):
    __tablename__ = "user_objective_history"

    id: Mapped[IntPK]

    user_id: Mapped[BigInt] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    activity: Mapped[Str] = mapped_column()
    final_progress: Mapped[float] = mapped_column()  # weight reached, kg
    objective: Mapped[float] = mapped_column()  # target weight, kg
    unit_of_measurement: Mapped[Str] = mapped_column()
    start_date: Mapped[datetime] = mapped_column()
    end_date: Mapped[datetime] = mapped_column()
    completion_percentage: Mapped[float] = mapped_column()
    status: Mapped[Str] = mapped_column()  # 'completed' or 'failed'
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    user: Mapped["User"] = relationship()
