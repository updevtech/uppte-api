from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.pets import service
from app.modules.pets.schemas import PetCreate, PetRead, PetUpdate

router = APIRouter(prefix="/pets", tags=["pets"])


@router.get("", response_model=list[PetRead])
def list_pets(db: DbSession, current_user: CurrentUser) -> list[PetRead]:
    return service.list_pets(db, current_user)


@router.post("", response_model=PetRead, status_code=status.HTTP_201_CREATED)
def create_pet(payload: PetCreate, db: DbSession, current_user: CurrentUser) -> PetRead:
    return service.create_pet(db, payload, current_user)


@router.get("/{pet_id}", response_model=PetRead)
def get_pet(pet_id: UUID, db: DbSession, current_user: CurrentUser) -> PetRead:
    return service.get_pet(db, pet_id, current_user)


@router.patch("/{pet_id}", response_model=PetRead)
def update_pet(
    pet_id: UUID,
    payload: PetUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> PetRead:
    return service.update_pet(db, pet_id, payload, current_user)


@router.delete("/{pet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_pet(pet_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_pet(db, pet_id, current_user)
