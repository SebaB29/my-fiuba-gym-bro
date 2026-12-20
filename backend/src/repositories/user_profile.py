from datetime import date, datetime

from src.dtos.user_profile_dtos import UserOnboardingDTO, UserProfileUpdateDTO

from .base import BaseRepository
from .models.user import User
from .models.user_health_data import UserHealthData


class UserProfileRepository(BaseRepository):

    def get_user(self, user_id: float) -> User | None:
        return self.db_session.get(User, int(user_id))

    def update_profile(self, user: User, data: UserProfileUpdateDTO) -> User:
        # Only fields that were sent are changed, so a partial update keeps the rest.
        changes = data.model_dump(exclude_unset=True)
        for field, value in changes.items():
            setattr(user, field, value)
        self.db_session.commit()
        self.db_session.refresh(user)
        return user

    def save_onboarding(self, user: User, data: UserOnboardingDTO) -> User:
        """Store the profile and the first measurement together, or neither."""
        user.sex = data.sex
        user.birth_date = data.birth_date
        self.db_session.add(
            UserHealthData(
                user_id=user.id,
                weight=data.weight,
                height=data.height,
                activity_level=data.activity_level,
                date=datetime.combine(data.measured_on, datetime.min.time()),
            )
        )
        self.db_session.commit()
        self.db_session.refresh(user)
        return user
