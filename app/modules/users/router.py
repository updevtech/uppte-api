from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.users import service
from app.modules.users.schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
def list_users(db: DbSession, current_user: CurrentUser) -> list[UserRead]:
    return service.list_users(db, current_user)


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: DbSession, current_user: CurrentUser) -> UserRead:
    return service.create_user(db, payload, current_user)
