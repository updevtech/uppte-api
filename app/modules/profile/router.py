from fastapi import APIRouter

from app.common.deps import CurrentUser, DbSession
from app.modules.users.schemas import UserRead, UserUpdate
from app.modules.users.service import update_user

router = APIRouter(prefix="/me", tags=["profile"])


@router.get("", response_model=UserRead)
def get_profile(current_user: CurrentUser) -> UserRead:
    return current_user


@router.patch("", response_model=UserRead)
def update_profile(payload: UserUpdate, current_user: CurrentUser, db: DbSession) -> UserRead:
    return update_user(current_user, payload, db)
