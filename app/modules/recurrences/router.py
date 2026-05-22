from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.recurrences import service
from app.modules.recurrences.schemas import RecurrenceCreate, RecurrenceRead, RecurrenceUpdate

router = APIRouter(prefix="/recurrences", tags=["recurrences"])


@router.get("", response_model=list[RecurrenceRead])
def list_recurrences(db: DbSession, current_user: CurrentUser) -> list[RecurrenceRead]:
    return service.list_recurrences(db, current_user)


@router.post("", response_model=RecurrenceRead, status_code=status.HTTP_201_CREATED)
def create_recurrence(
    payload: RecurrenceCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> RecurrenceRead:
    return service.create_recurrence(db, payload, current_user)


@router.get("/{recurrence_id}", response_model=RecurrenceRead)
def get_recurrence(recurrence_id: UUID, db: DbSession, current_user: CurrentUser) -> RecurrenceRead:
    return service.get_recurrence(db, recurrence_id, current_user)


@router.patch("/{recurrence_id}", response_model=RecurrenceRead)
def update_recurrence(
    recurrence_id: UUID,
    payload: RecurrenceUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> RecurrenceRead:
    return service.update_recurrence(db, recurrence_id, payload, current_user)


@router.delete("/{recurrence_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recurrence(recurrence_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_recurrence(db, recurrence_id, current_user)
