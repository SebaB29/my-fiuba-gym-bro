from datetime import datetime
from typing import Optional, Sequence

import sqlalchemy as sa
from src.repositories.models.user_daily_calories_goal import UserDailyCaloriesGoal
from src.repositories.models.user_food import UserFood

from .base import BaseRepository


class UserDailyCaloriesGoalRepository(BaseRepository):

    # ====================== MANAGING ====================== #

    def save_daily_calories_goal_data(
        self,
        user_id: float,
        amount_of_calories: int,
        date: datetime,
        objective: Optional[str] = None,
    ) -> UserDailyCaloriesGoal:
        goal = UserDailyCaloriesGoal(
            user_id=user_id,
            amount_of_calories=amount_of_calories,
            date=date,
            objective=objective,
        )

        self.db_session.add(goal)
        self.db_session.commit()
        self.db_session.refresh(goal)
        return goal

    # ====================== QUERYING ====================== #

    def get_all_user_daily_calories_goal_data(self, user_id: float) -> Sequence[UserDailyCaloriesGoal]:
        return (
            self.db_session.execute(
                sa.select(UserDailyCaloriesGoal)
                .where(UserDailyCaloriesGoal.user_id == user_id)
                .order_by(UserDailyCaloriesGoal.date, UserDailyCaloriesGoal.id)
            )
            .scalars()
            .all()
        )

    def get_last_user_daily_calories_goal_data(self, user_id: float) -> Optional[UserDailyCaloriesGoal]:
        return (
            self.db_session.query(UserDailyCaloriesGoal)
            .filter(UserDailyCaloriesGoal.user_id == user_id)
            .order_by(sa.desc(UserDailyCaloriesGoal.date), sa.desc(UserDailyCaloriesGoal.id))
            .first()
        )

    def get_latest_goal_before(self, user_id: float, before: datetime) -> Optional[UserDailyCaloriesGoal]:
        """Most recent goal that was set strictly before the given instant."""
        return (
            self.db_session.query(UserDailyCaloriesGoal)
            .filter(
                UserDailyCaloriesGoal.user_id == user_id,
                UserDailyCaloriesGoal.date < before,
            )
            .order_by(sa.desc(UserDailyCaloriesGoal.date), sa.desc(UserDailyCaloriesGoal.id))
            .first()
        )

    def sum_consumed_calories(self, user_id: float, start: datetime, end: datetime) -> float:
        total = (
            self.db_session.query(sa.func.coalesce(sa.func.sum(UserFood.calories), 0.0))
            .filter(
                UserFood.user_id == user_id,
                UserFood.date >= start,
                UserFood.date < end,
            )
            .scalar()
        )
        return float(total or 0.0)
