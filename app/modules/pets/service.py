from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.customers.service import get_customer
from app.modules.pets.models import Pet
from app.modules.pets.schemas import PetCreate, PetUpdate
from app.modules.users.models import User


def list_pets(db: Session, current_user: User) -> list[Pet]:
    query = select(Pet).where(Pet.status != "deleted").order_by(Pet.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Pet.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_pet(db: Session, pet_id: UUID, current_user: User) -> Pet:
    pet = db.get(Pet, pet_id)
    if pet is None or pet.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pet nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and pet.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Pet fora do escopo.")
    return pet


def create_pet(db: Session, data: PetCreate, current_user: User) -> Pet:
    customer = get_customer(db, data.customer_id, current_user)
    company_id = resolve_company_id(current_user, data.company_id or customer.company_id)
    pet = Pet(
        company_id=company_id,
        customer_id=data.customer_id,
        name=data.name,
        species=data.species,
        breed=data.breed,
        size=data.size,
    )
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


def update_pet(db: Session, pet_id: UUID, data: PetUpdate, current_user: User) -> Pet:
    pet = get_pet(db, pet_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(pet, field, value)
    db.add(pet)
    db.commit()
    db.refresh(pet)
    return pet


def delete_pet(db: Session, pet_id: UUID, current_user: User) -> None:
    pet = get_pet(db, pet_id, current_user)
    pet.status = "deleted"
    db.add(pet)
    db.commit()
