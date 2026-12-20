from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from src.dtos.user_auth_dtos import AuthResponseDTO, UserLoginDTO, UserSignUpDTO
from src.repositories.users import UsersRepository
from src.services.passwords import hash_password, verify_password


class UserAuthService:

    def __init__(self, db_session: Session):
        self.users_repo = UsersRepository(db_session)

    def sign_up_user(self, user_data: UserSignUpDTO) -> AuthResponseDTO:
        user = self.users_repo.save_new_user(user_data)
        return AuthResponseDTO(
            id=user.id,
            name=user.name,
            surname=user.surname,
            username=user.username,
            email=user.email,
            status=True,
        )

    def login_user(self, user_data: UserLoginDTO) -> AuthResponseDTO:
        invalid = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")

        user = self.users_repo.get_user_by_email(user_data.email)
        if not user:
            raise invalid

        valid, needs_rehash = verify_password(user.password, user_data.password)
        if not valid:
            raise invalid
        if needs_rehash:
            self.users_repo.set_password_hash(user, hash_password(user_data.password))
        return AuthResponseDTO(
            id=user.id,
            name=user.name,
            surname=user.surname,
            username=user.username,
            email=user.email,
            status=True,
        )
