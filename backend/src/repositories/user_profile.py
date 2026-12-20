from src.dtos.user_profile_dtos import UserProfileUpdateDTO

from .base import BaseRepository
from .models.user import User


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
