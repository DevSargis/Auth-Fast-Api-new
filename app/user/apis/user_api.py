from fastapi import APIRouter, Depends, HTTPException, status

from app.user.dependencies import get_user_service
from app.user.entities.user_schemas import CreateUserRequest, UserResponse
from app.user.exceptions.user_exceptions import UserAlreadyExistsError
from app.user.services.user_service import UserService


router = APIRouter()


@router.get("", response_model=list[UserResponse])
async def list_users(service: UserService = Depends(get_user_service)) -> list[UserResponse]:
    users = await service.list_users()
    return [UserResponse.model_validate(user) for user in users]


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: CreateUserRequest,
    service: UserService = Depends(get_user_service),
) -> UserResponse:
    try:
        user = await service.create_user(email=payload.email, full_name=payload.full_name)
    except UserAlreadyExistsError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="resource conflict") from exc
    return UserResponse.model_validate(user)
