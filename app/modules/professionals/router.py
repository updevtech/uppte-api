from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.professionals import service
from app.modules.professionals.schemas import ProfessionalCreate, ProfessionalRead, ProfessionalUpdate

router = APIRouter(prefix="/professionals", tags=["professionals"])


@router.get("", response_model=list[ProfessionalRead])
def list_professionals(db: DbSession, current_user: CurrentUser) -> list[ProfessionalRead]:
    return service.list_professionals(db, current_user)


@router.post("", response_model=ProfessionalRead, status_code=status.HTTP_201_CREATED)
def create_professional(
    payload: ProfessionalCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ProfessionalRead:
    return service.create_professional(db, payload, current_user)


@router.get("/{professional_id}", response_model=ProfessionalRead)
def get_professional(
    professional_id: UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> ProfessionalRead:
    return service.get_professional(db, professional_id, current_user)


@router.patch("/{professional_id}", response_model=ProfessionalRead)
def update_professional(
    professional_id: UUID,
    payload: ProfessionalUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> ProfessionalRead:
    return service.update_professional(db, professional_id, payload, current_user)


@router.delete("/{professional_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_professional(professional_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_professional(db, professional_id, current_user)
