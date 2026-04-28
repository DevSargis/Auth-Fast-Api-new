from sqlalchemy import select

from app.core.base_repository import BaseRepository
from app.user.entities.user_entity import UserEntity


class UserRepository(BaseRepository):

    @staticmethod
    def _to_entity(model: UserEntity) -> UserEntity:
        return model

    async def list_users(self) -> list[UserEntity]:
        result = await self._session.execute(select(UserEntity).order_by(UserEntity.created_at.desc()))
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]

    async def get_by_email(self, email: str) -> UserEntity | None:
        result = await self._session.execute(select(UserEntity).where(UserEntity.email == email))
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_entity(model)

    async def create_user(self, email: str, full_name: str) -> UserEntity:
        model = UserEntity(email=email, full_name=full_name, is_active=True)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)
