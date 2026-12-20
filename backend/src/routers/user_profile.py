from fastapi import APIRouter, status
from src.deps.database import DBSessionDependency
from src.dtos.user_profile_dtos import (
    UserOnboardingDTO,
    UserOnboardingStatusDTO,
    UserProfileResponseDTO,
    UserProfileUpdateDTO,
)
from src.services.user_profile import UserProfileService

router = APIRouter(prefix="/user-profile", tags=["UserProfile"])


@router.get("/{user_id}", status_code=status.HTTP_200_OK)
def get_user_profile(user_id: float, db: DBSessionDependency) -> UserProfileResponseDTO:
    return UserProfileService(db).get_profile(user_id)


@router.put("/{user_id}", status_code=status.HTTP_200_OK)
def update_user_profile(
    user_id: float, data: UserProfileUpdateDTO, db: DBSessionDependency
) -> UserProfileResponseDTO:
    return UserProfileService(db).update_profile(user_id, data)


@router.get("/{user_id}/onboarding-status", status_code=status.HTTP_200_OK)
def get_onboarding_status(user_id: float, db: DBSessionDependency) -> UserOnboardingStatusDTO:
    return UserProfileService(db).get_onboarding_status(user_id)


@router.post("/{user_id}/onboarding", status_code=status.HTTP_201_CREATED)
def complete_onboarding(
    user_id: float, data: UserOnboardingDTO, db: DBSessionDependency
) -> UserOnboardingStatusDTO:
    return UserProfileService(db).complete_onboarding(user_id, data)
