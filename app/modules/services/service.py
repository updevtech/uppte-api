from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.services.models import PetService
from app.modules.services.schemas import PetServiceCreate, PetServiceUpdate
from app.modules.users.models import User


def list_services(db: Session, current_user: User) -> list[PetService]:
    query = select(PetService).where(PetService.status != "deleted").order_by(PetService.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(PetService.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_service(db: Session, service_id: UUID, current_user: User) -> PetService:
    item = db.get(PetService, service_id)
    if item is None or item.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Servico nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Servico fora do escopo.")
    return item


def create_service(db: Session, data: PetServiceCreate, current_user: User) -> PetService:
    item = PetService(company_id=resolve_company_id(current_user, data.company_id), **data.model_dump(exclude={"company_id"}))
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_service(db: Session, service_id: UUID, data: PetServiceUpdate, current_user: User) -> PetService:
    item = get_service(db, service_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_service(db: Session, service_id: UUID, current_user: User) -> None:
    item = get_service(db, service_id, current_user)
    item.status = "deleted"
    db.add(item)
    db.commit()
