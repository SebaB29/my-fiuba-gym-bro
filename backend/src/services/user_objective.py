from datetime import datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.config.nutrition import OBJECTIVE_LOSS_WEIGHT
from src.dtos.user_objective_dtos import (
    UserObjectiveCreationDTO,
    UserObjectiveHistoryResponseDTO,
    UserObjectiveResponseDTO,
    UserObjectiveUpdateDTO,
)
from src.repositories.models.user_objective import UserObjective
from src.repositories.user_health_data import UserHealthRepository
from src.repositories.user_objectives import UserObjectiveRepository
from src.services.weight_objective import end_of_day, is_reached, progress_percentage, validate_target


class UserObjectiveService:

    def __init__(self, db_session: Session):
        self.objectives_repo = UserObjectiveRepository(db_session)
        self.health_repo = UserHealthRepository(db_session)

    # ====================== HELPERS ====================== #

    def _latest_weight(self, user_id: float) -> Optional[float]:
        last = self.health_repo.get_last_user_health_data(user_id)
        return last.weight if last else None

    def _to_response(self, objective: UserObjective, current_weight: float) -> UserObjectiveResponseDTO:
        return UserObjectiveResponseDTO(
            id=objective.id,
            activity=objective.activity,
            unit_of_measurement=objective.unit_of_measurement,
            start_weight=objective.start_weight,
            target_weight=objective.objective,
            current_weight=current_weight,
            progress_percentage=progress_percentage(objective.start_weight, objective.objective, current_weight),
            start_date=objective.start_date,
            end_date=objective.end_date,
        )

    def _settle_finished(self, user_id: float) -> None:
        """Move objectives that were reached or have expired into history."""
        latest = self._latest_weight(user_id)
        now = datetime.now()
        for objective in self.objectives_repo.get_all_user_objective_data(user_id):
            current = latest if latest is not None else objective.start_weight
            percentage = progress_percentage(objective.start_weight, objective.objective, current)
            if is_reached(objective.start_weight, objective.objective, current):
                self.objectives_repo.move_to_history(objective, current, percentage, "completed")
            elif now > objective.end_date:
                self.objectives_repo.move_to_history(objective, current, percentage, "failed")

    # ====================== MANAGING ====================== #

    def create_user_objective(self, user_id: float, user_objective_data: UserObjectiveCreationDTO) -> None:
        start_weight = self._latest_weight(user_id)
        if start_weight is None:
            raise HTTPException(
                status_code=400,
                detail="Primero cargá tu peso en Mi Salud para poder crear un objetivo",
            )
        try:
            validate_target(user_objective_data.activity, start_weight, user_objective_data.target_weight)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error))

        # Only one active objective at a time: the new one replaces the previous.
        for objective in self.objectives_repo.get_all_user_objective_data(user_id):
            self.objectives_repo.delete_objective_data(objective)

        self.objectives_repo.save_objective_data(
            user_id=user_id,
            activity=user_objective_data.activity,
            start_weight=start_weight,
            target_weight=user_objective_data.target_weight,
            start_date=datetime.now(),
            end_date=end_of_day(user_objective_data.end_date),
        )

    def get_all_user_objectives(self, user_id: float) -> list[UserObjectiveResponseDTO]:
        self._settle_finished(user_id)
        latest = self._latest_weight(user_id)
        return [
            self._to_response(objective, latest if latest is not None else objective.start_weight)
            for objective in self.objectives_repo.get_all_user_objective_data(user_id)
        ]

    def get_last_user_objective(self, user_id: float) -> Optional[UserObjectiveResponseDTO]:
        objectives = self.get_all_user_objectives(user_id)
        return objectives[0] if objectives else None

    def get_user_objective_history(self, user_id: float) -> list[UserObjectiveHistoryResponseDTO]:
        self._settle_finished(user_id)
        return [
            UserObjectiveHistoryResponseDTO(
                id=entry.id,
                activity=entry.activity,
                final_progress=entry.final_progress,
                objective=entry.objective,
                unit_of_measurement=entry.unit_of_measurement,
                start_date=entry.start_date,
                end_date=entry.end_date,
                completion_percentage=entry.completion_percentage,
                status=entry.status,
                created_at=entry.created_at,
            )
            for entry in self.objectives_repo.get_all_user_objective_history(user_id)
        ]

    def update_user_objective(
        self, user_id: float, user_objective_id: float, user_objective_data: UserObjectiveUpdateDTO
    ) -> None:
        objective = self.objectives_repo.get_user_objective(user_id, user_objective_id)
        if not objective:
            raise HTTPException(status_code=404, detail="User objective not found")
        try:
            validate_target(user_objective_data.activity, objective.start_weight, user_objective_data.target_weight)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error))
        self.objectives_repo.update_objective_data(
            objective,
            activity=user_objective_data.activity,
            target_weight=user_objective_data.target_weight,
            end_date=end_of_day(user_objective_data.end_date),
        )

    def delete_user_objective(self, user_id: float, user_objective_id: float) -> None:
        objective = self.objectives_repo.get_user_objective(user_id, user_objective_id)
        if not objective:
            raise HTTPException(status_code=404, detail="User objective not found")
        self.objectives_repo.delete_objective_data(objective)
