from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.finance import service
from app.modules.finance.schemas import FinanceEntryCreate, FinanceEntryRead, FinanceEntryUpdate

router = APIRouter(prefix="/finance", tags=["finance"])


@router.get("", response_model=list[FinanceEntryRead])
def list_finance_entries(db: DbSession, current_user: CurrentUser) -> list[FinanceEntryRead]:
    return service.list_finance_entries(db, current_user)


@router.post("", response_model=FinanceEntryRead, status_code=status.HTTP_201_CREATED)
def create_finance_entry(
    payload: FinanceEntryCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> FinanceEntryRead:
    return service.create_finance_entry(db, payload, current_user)


@router.get("/{entry_id}", response_model=FinanceEntryRead)
def get_finance_entry(entry_id: UUID, db: DbSession, current_user: CurrentUser) -> FinanceEntryRead:
    return service.get_finance_entry(db, entry_id, current_user)


@router.patch("/{entry_id}", response_model=FinanceEntryRead)
def update_finance_entry(
    entry_id: UUID,
    payload: FinanceEntryUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> FinanceEntryRead:
    return service.update_finance_entry(db, entry_id, payload, current_user)
