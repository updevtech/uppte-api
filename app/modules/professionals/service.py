from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.professionals.models import Professional
from app.modules.professionals.schemas import ProfessionalCreate, ProfessionalUpdate
from app.modules.users.models import User


def list_professionals(db: Session, current_user: User) -> list[Professional]:
    query = select(Professional).where(Professional.status != "deleted").order_by(Professional.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Professional.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_professional(db: Session, professional_id: UUID, current_user: User) -> Professional:
    item = db.get(Professional, professional_id)
    if item is None or item.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Profissional nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Profissional fora do escopo.")
    return item


def create_professional(db: Session, data: ProfessionalCreate, current_user: User) -> Professional:
    item = Professional(
        company_id=resolve_company_id(current_user, data.company_id),
        **data.model_dump(exclude={"company_id"}),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_professional(
    db: Session,
    professional_id: UUID,
    data: ProfessionalUpdate,
    current_user: User,
) -> Professional:
    item = get_professional(db, professional_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_professional(db: Session, professional_id: UUID, current_user: User) -> None:
    item = get_professional(db, professional_id, current_user)
    item.status = "deleted"
    db.add(item)
    db.commit()
