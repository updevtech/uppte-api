from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.services import service
from app.modules.services.schemas import PetServiceCreate, PetServiceRead, PetServiceUpdate

router = APIRouter(prefix="/services", tags=["services"])


@router.get("", response_model=list[PetServiceRead])
def list_services(db: DbSession, current_user: CurrentUser) -> list[PetServiceRead]:
    return service.list_services(db, current_user)


@router.post("", response_model=PetServiceRead, status_code=status.HTTP_201_CREATED)
def create_service(payload: PetServiceCreate, db: DbSession, current_user: CurrentUser) -> PetServiceRead:
    return service.create_service(db, payload, current_user)


@router.get("/{service_id}", response_model=PetServiceRead)
def get_service(service_id: UUID, db: DbSession, current_user: CurrentUser) -> PetServiceRead:
    return service.get_service(db, service_id, current_user)


@router.patch("/{service_id}", response_model=PetServiceRead)
def update_service(
    service_id: UUID,
    payload: PetServiceUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> PetServiceRead:
    return service.update_service(db, service_id, payload, current_user)


@router.delete("/{service_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_service(service_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_service(db, service_id, current_user)
