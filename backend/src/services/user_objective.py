from datetime import date, datetime
from typing import Optional

from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.config.nutrition import OBJECTIVE_MAINTENANCE
from src.dtos.user_objective_dtos import (
    UserObjectiveCreationDTO,
    UserObjectiveHistoryResponseDTO,
    UserObjectiveResponseDTO,
    UserObjectiveUpdateDTO,
)
from src.repositories.models.user_objective import UserObjective
from src.repositories.user_exercises import UserExercisesRepository
from src.repositories.user_foods import UserFoodsRepository
from src.repositories.user_health_data import UserHealthRepository
from src.repositories.user_objectives import UserObjectiveRepository
from src.repositories.user_profile import UserProfileRepository
from src.services.calorie_calculator import age_on, calculate_daily_calories
from src.services.weight_objective import (
    ENERGY_PER_KG,
    calculate_progress_kg,
    end_of_day,
    goal_kg,
    is_reached,
    net_calories_by_day,
    progress_percentage,
    validate_target,
)


class UserObjectiveService:

    def __init__(self, db_session: Session):
        self.objectives_repo = UserObjectiveRepository(db_session)
        self.health_repo = UserHealthRepository(db_session)
        self.profile_repo = UserProfileRepository(db_session)
        self.foods_repo = UserFoodsRepository(db_session)
        self.exercises_repo = UserExercisesRepository(db_session)

    # ====================== HELPERS ====================== #

    def _latest_weight(self, user_id: float) -> Optional[float]:
        last = self.health_repo.get_last_user_health_data(user_id)
        return last.weight if last else None

    def _baseline(self, user_id: float, on: date) -> Optional[float]:
        """Maintenance calories (TDEE) from the profile and last measurement.

        Not the stored daily goal: that one already includes the weight-loss or gain adjustment.
        """
        user = self.profile_repo.get_user(user_id)
        health = self.health_repo.get_last_user_health_data(user_id)
        if user is None or health is None or not (user.sex and user.birth_date and user.activity_level):
            return None
        try:
            return calculate_daily_calories(
                sex=user.sex,
                age=age_on(user.birth_date, on),
                weight_kg=health.weight,
                height_cm=health.height,
                activity_level=user.activity_level,
                objective=OBJECTIVE_MAINTENANCE,
            )
        except ValueError:
            return None

    def _to_response(self, objective: UserObjective, baseline_available: bool) -> UserObjectiveResponseDTO:
        goal = goal_kg(objective.start_weight, objective.objective)
        progress = objective.current_progress
        return UserObjectiveResponseDTO(
            id=objective.id,
            activity=objective.activity,
            unit_of_measurement=objective.unit_of_measurement,
            start_weight=objective.start_weight,
            target_weight=objective.objective,
            progress_kg=progress,
            goal_kg=goal,
            progress_percentage=progress_percentage(progress, goal),
            progress_calories=round(progress * ENERGY_PER_KG),
            baseline_available=baseline_available,
            start_date=objective.start_date,
            end_date=objective.end_date,
        )

    def recalculate_progress(self, user_id: float) -> None:
        """Recompute every active objective's progress from scratch.

        Runs after each food or exercise change, so edits and deletions never leave stale deltas behind.
        """
        objectives = self.objectives_repo.get_all_user_objective_data(user_id)
        if not objectives:
            return
        today = datetime.now().date()
        baseline = self._baseline(user_id, today)
        intake = [(food.date.date(), food.calories) for food in self.foods_repo.get_all_user_foods(user_id)]
        burned = [(ex.date.date(), ex.calories) for ex in self.exercises_repo.get_all_user_exercises(user_id)]

        for objective in objectives:
            progress = 0.0
            if baseline is not None:
                start = objective.start_date.date()
                end = min(today, objective.end_date.date())
                daily_net = net_calories_by_day(intake, burned, start, end)
                progress = calculate_progress_kg(objective.activity, baseline, daily_net)
            self.objectives_repo.set_current_progress(objective, progress)

    def _settle_finished(self, user_id: float) -> None:
        """Move objectives that were reached or have expired into history."""
        now = datetime.now()
        for objective in self.objectives_repo.get_all_user_objective_data(user_id):
            goal = goal_kg(objective.start_weight, objective.objective)
            progress = objective.current_progress
            if is_reached(progress, goal):
                self.objectives_repo.move_to_history(
                    objective, progress, progress_percentage(progress, goal), "completed"
                )
            elif now > objective.end_date:
                self.objectives_repo.move_to_history(
                    objective, progress, progress_percentage(progress, goal), "failed"
                )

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
        self.recalculate_progress(user_id)

    def get_all_user_objectives(self, user_id: float) -> list[UserObjectiveResponseDTO]:
        self.recalculate_progress(user_id)
        self._settle_finished(user_id)
        baseline_available = self._baseline(user_id, datetime.now().date()) is not None
        return [
            self._to_response(objective, baseline_available)
            for objective in self.objectives_repo.get_all_user_objective_data(user_id)
        ]

    def get_last_user_objective(self, user_id: float) -> Optional[UserObjectiveResponseDTO]:
        objectives = self.get_all_user_objectives(user_id)
        return objectives[0] if objectives else None

    def get_user_objective_history(self, user_id: float) -> list[UserObjectiveHistoryResponseDTO]:
        self.recalculate_progress(user_id)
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
        self.recalculate_progress(user_id)

    def delete_user_objective(self, user_id: float, user_objective_id: float) -> None:
        objective = self.objectives_repo.get_user_objective(user_id, user_objective_id)
        if not objective:
            raise HTTPException(status_code=404, detail="User objective not found")
        self.objectives_repo.delete_objective_data(objective)
