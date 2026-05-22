from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.companies import service
from app.modules.companies.schemas import CompanyCreate, CompanyRead

router = APIRouter(prefix="/companies", tags=["companies"])


@router.get("", response_model=list[CompanyRead])
def list_companies(db: DbSession, current_user: CurrentUser) -> list[CompanyRead]:
    return service.list_companies(db, current_user)


@router.post("", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(
    payload: CompanyCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> CompanyRead:
    return service.create_company(db, payload, current_user)
