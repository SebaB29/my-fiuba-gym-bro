from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.config.nutrition import AGE_RANGE
from src.dtos.user_profile_dtos import UserProfileResponseDTO, UserProfileUpdateDTO
from src.repositories.user_profile import UserProfileRepository
from src.services.calorie_calculator import age_on


class UserProfileService:

    def __init__(self, db_session: Session):
        self.profile_repo = UserProfileRepository(db_session)

    def _get_user_or_404(self, user_id: float):  # type: ignore
        user = self.profile_repo.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
        return user

    def get_profile(self, user_id: float) -> UserProfileResponseDTO:
        user = self._get_user_or_404(user_id)
        return UserProfileResponseDTO(id=user.id, sex=user.sex, birth_date=user.birth_date)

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
        return UserProfileResponseDTO(id=user.id, sex=user.sex, birth_date=user.birth_date)
