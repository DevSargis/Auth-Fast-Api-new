from datetime import datetime
from uuid import UUID

from pydantic import EmailStr

from app.core.base_schemas import BaseRequest, BaseResponse


class CreateUserRequest(BaseRequest):
    email: EmailStr
    full_name: str


class UserResponse(BaseResponse):
    id: UUID
    email: EmailStr
    full_name: str
    is_active: bool
    created_at: datetime
