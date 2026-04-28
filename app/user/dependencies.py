from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.user.repositories.user_repository import UserRepository
from app.user.services.user_service import UserService


def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    repository = UserRepository(session=session)
    return UserService(repository=repository)
