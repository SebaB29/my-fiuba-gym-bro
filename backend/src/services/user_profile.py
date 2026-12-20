from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.config.nutrition import AGE_RANGE
from src.dtos.user_profile_dtos import (
    UserOnboardingDTO,
    UserOnboardingStatusDTO,
    UserProfileResponseDTO,
    UserProfileUpdateDTO,
)
from src.repositories.user_health_data import UserHealthRepository
from src.repositories.user_profile import UserProfileRepository
from src.services.calorie_calculator import age_on


def _to_profile_dto(user) -> UserProfileResponseDTO:  # type: ignore
    return UserProfileResponseDTO(
        id=user.id,
        sex=user.sex,
        birth_date=user.birth_date,
        activity_level=user.activity_level,
    )


class UserProfileService:

    def __init__(self, db_session: Session):
        self.profile_repo = UserProfileRepository(db_session)
        self.health_repo = UserHealthRepository(db_session)

    def _get_user_or_404(self, user_id: float):  # type: ignore
        user = self.profile_repo.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
        return user

    def get_profile(self, user_id: float) -> UserProfileResponseDTO:
        user = self._get_user_or_404(user_id)
        return _to_profile_dto(user)

    def update_profile(self, user_id: float, data: UserProfileUpdateDTO) -> UserProfileResponseDTO:
        user = self._get_user_or_404(user_id)

        if data.birth_date is not None:
            age = age_on(data.birth_date, date.today())
            low, high = AGE_RANGE
            if not low <= age <= high:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"La edad calculada ({age}) debe estar entre {low} y {high} años",
                )

        user = self.profile_repo.update_profile(user, data)
        return _to_profile_dto(user)

    def _age_check(self, birth_date: date) -> None:
        age = age_on(birth_date, date.today())
        low, high = AGE_RANGE
        if not low <= age <= high:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"La edad calculada ({age}) debe estar entre {low} y {high} años",
            )

    def get_onboarding_status(self, user_id: float) -> UserOnboardingStatusDTO:
        """What the app still needs before the user can use it. Empty `missing` means complete."""
        user = self._get_user_or_404(user_id)
        last_health = self.health_repo.get_last_user_health_data(user_id)

        missing: list[str] = []
        if not user.sex:
            missing.append("sex")
        if not user.birth_date:
            missing.append("birth_date")
        if not user.activity_level:
            missing.append("activity_level")
        if last_health is None:
            missing.append("measurement")

        return UserOnboardingStatusDTO(complete=not missing, missing=missing)

    def complete_onboarding(self, user_id: float, data: UserOnboardingDTO) -> UserOnboardingStatusDTO:
        user = self._get_user_or_404(user_id)
        if data.birth_date > date.today():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La fecha de nacimiento no puede ser futura",
            )
        self._age_check(data.birth_date)

        self.profile_repo.save_onboarding(user, data)
        return self.get_onboarding_status(user_id)
