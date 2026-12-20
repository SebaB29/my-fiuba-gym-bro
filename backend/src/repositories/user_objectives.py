from datetime import datetime
from typing import List, Optional

import sqlalchemy as sa
from sqlalchemy.orm import Session

from src.repositories.models.user_objective import UserObjective, UserObjectiveHistory
from .base import BaseRepository


class UserObjectiveRepository(BaseRepository):
    def __init__(self, db_session: Session):
        super().__init__(db_session)

    def save_objective_data(
        self,
        user_id: float,
        activity: str,
        start_weight: float,
        target_weight: float,
        start_date: datetime,
        end_date: datetime,
    ) -> UserObjective:
        user_objective = UserObjective(
            user_id=user_id,
            activity=activity,
            start_weight=start_weight,
            objective=target_weight,
            unit_of_measurement="kg",
            start_date=start_date,
            end_date=end_date,
        )
        self.db_session.add(user_objective)
        self.db_session.commit()
        self.db_session.refresh(user_objective)
        return user_objective

    def get_all_user_objective_data(self, user_id: float) -> List[UserObjective]:
        return list(
            self.db_session.execute(
                sa.select(UserObjective)
                .where(UserObjective.user_id == user_id)
                .order_by(sa.desc(UserObjective.id))
            ).scalars().all()
        )

    def get_user_objective(self, user_id: float, user_objective_id: float) -> Optional[UserObjective]:
        return self.db_session.execute(
            sa.select(UserObjective).where(
                UserObjective.user_id == user_id, UserObjective.id == user_objective_id
            )
        ).scalar_one_or_none()

    def update_objective_data(
        self,
        user_objective: UserObjective,
        activity: str,
        target_weight: float,
        end_date: datetime,
    ) -> None:
        user_objective.activity = activity
        user_objective.objective = target_weight
        user_objective.end_date = end_date
        self.db_session.commit()

    def set_current_progress(self, user_objective: UserObjective, progress_kg: float) -> None:
        if user_objective.current_progress != progress_kg:
            user_objective.current_progress = progress_kg
            self.db_session.commit()

    def delete_objective_data(self, user_objective: UserObjective) -> None:
        self.db_session.delete(user_objective)
        self.db_session.commit()

    def move_to_history(
        self, user_objective: UserObjective, final_progress: float, completion_percentage: float, status: str
    ) -> None:
        self.db_session.add(
            UserObjectiveHistory(
                user_id=user_objective.user_id,
                activity=user_objective.activity,
                final_progress=final_progress,
                objective=user_objective.objective,
                unit_of_measurement="kg",
                start_date=user_objective.start_date,
                end_date=user_objective.end_date,
                completion_percentage=completion_percentage,
                status=status,
                created_at=datetime.utcnow(),
            )
        )
        self.db_session.delete(user_objective)
        self.db_session.commit()

    def get_all_user_objective_history(self, user_id: float) -> list[UserObjectiveHistory]:
        return self.db_session.query(UserObjectiveHistory).filter(
            UserObjectiveHistory.user_id == user_id
        ).order_by(UserObjectiveHistory.created_at.desc()).all()
