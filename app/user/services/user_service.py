from app.core.base_service import BaseService
from app.user.entities.user_entity import UserEntity
from app.user.exceptions.user_exceptions import UserAlreadyExistsError
from app.user.repositories.user_repository import UserRepository


class UserService(BaseService):
    def __init__(self, repository: UserRepository):
        self._repository = repository

    async def list_users(self) -> list[UserEntity]:
        return await self._repository.list_users()

    async def create_user(self, email: str, full_name: str) -> UserEntity:
        existing_user = await self._repository.get_by_email(email=email)
        if existing_user:
            raise UserAlreadyExistsError(f"user with email {email} already exists")
        return await self._repository.create_user(email=email, full_name=full_name)
