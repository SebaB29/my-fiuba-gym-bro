from datetime import date, datetime, time, timedelta
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.dtos.user_daily_calories_goal_dtos import (
    UserDailyCaloriesGoalCreationDTO,
    UserDailyCaloriesGoalReponseDTO,
    UserDailyCaloriesRecommendationRequestDTO,
    UserDailyCaloriesSummaryDTO,
)
from src.repositories.user_daily_calories_goal import UserDailyCaloriesGoalRepository
from src.repositories.user_health_data import UserHealthRepository
from src.repositories.user_profile import UserProfileRepository
from src.services.calorie_calculator import age_on, calculate_daily_calories


def _to_dto(goal) -> UserDailyCaloriesGoalReponseDTO:  # type: ignore
    return UserDailyCaloriesGoalReponseDTO(
        id=goal.id,
        amount_of_calories=goal.amount_of_calories,
        date=goal.date,
        objective=goal.objective,
    )


class UserDailyCaloriesGoalService:

    def __init__(self, db_session: Session):
        self.daily_calories_goals_repo = UserDailyCaloriesGoalRepository(db_session)
        self.health_repo = UserHealthRepository(db_session)
        self.profile_repo = UserProfileRepository(db_session)

    # ====================== MANAGING ====================== #

    def create_user_daily_calories_goal(
        self, user_id: float, user_daily_calories_goal_data: UserDailyCaloriesGoalCreationDTO
    ) -> None:
        self.daily_calories_goals_repo.save_daily_calories_goal_data(
            user_id,
            amount_of_calories=user_daily_calories_goal_data.amount_of_calories,
            date=user_daily_calories_goal_data.date,
        )

    def recommend_user_daily_calories_goal(
        self, user_id: float, data: UserDailyCaloriesRecommendationRequestDTO
    ) -> UserDailyCaloriesGoalReponseDTO:
        """Calculate a goal from the stored profile and measurements, then save it."""
        user = self.profile_repo.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")

        health = self.health_repo.get_last_user_health_data(user_id)
        if health is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Primero cargá tu peso y altura para calcular el objetivo",
            )

        age = age_on(user.birth_date, data.date) if user.birth_date else None
        try:
            calories = calculate_daily_calories(
                sex=user.sex,
                age=age,
                weight_kg=health.weight,
                height_cm=health.height,
                activity_level=health.activity_level,
                objective=data.objective,
            )
        except ValueError as error:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(error))

        goal = self.daily_calories_goals_repo.save_daily_calories_goal_data(
            user_id,
            amount_of_calories=calories,
            date=datetime.combine(data.date, time.min),
            objective=data.objective,
        )
        return _to_dto(goal)

    # ====================== QUERYING ====================== #

    def get_all_user_daily_calories_goal(self, user_id: float) -> List[UserDailyCaloriesGoalReponseDTO]:
        goals = self.daily_calories_goals_repo.get_all_user_daily_calories_goal_data(user_id)

        if not goals:
            raise HTTPException(
                status_code=404, detail="No se encontró el objetivo diario de calorías del usuario"
            )

        return [_to_dto(goal) for goal in goals]

    def get_last_user_daily_calories_goal(self, user_id: float) -> Optional[UserDailyCaloriesGoalReponseDTO]:
        goal = self.daily_calories_goals_repo.get_last_user_daily_calories_goal_data(user_id)
        return _to_dto(goal) if goal is not None else None

    def get_daily_summary(self, user_id: float, day: date) -> UserDailyCaloriesSummaryDTO:
        """Goal in effect on `day` versus calories consumed that day."""
        start = datetime.combine(day, time.min)
        end = start + timedelta(days=1)

        goal = self.daily_calories_goals_repo.get_latest_goal_before(user_id, end)
        consumed = self.daily_calories_goals_repo.sum_consumed_calories(user_id, start, end)

        if goal is None:
            return UserDailyCaloriesSummaryDTO(
                date=day, goal=None, consumed=consumed, remaining=None, objective=None
            )

        return UserDailyCaloriesSummaryDTO(
            date=day,
            goal=goal.amount_of_calories,
            consumed=consumed,
            remaining=goal.amount_of_calories - consumed,
            objective=goal.objective,
        )
