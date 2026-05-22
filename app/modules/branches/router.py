from fastapi import APIRouter, status

from app.common.deps import DbSession
from app.modules.branches import service
from app.modules.branches.schemas import BranchCreate, BranchRead

router = APIRouter(prefix="/branches", tags=["branches"])


@router.get("", response_model=list[BranchRead])
def list_branches(db: DbSession) -> list[BranchRead]:
    return service.list_branches(db)


@router.post("", response_model=BranchRead, status_code=status.HTTP_201_CREATED)
def create_branch(payload: BranchCreate, db: DbSession) -> BranchRead:
    return service.create_branch(db, payload)
