from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.recurrences.models import Recurrence
from app.modules.recurrences.schemas import RecurrenceCreate, RecurrenceUpdate
from app.modules.users.models import User


def list_recurrences(db: Session, current_user: User) -> list[Recurrence]:
    query = select(Recurrence).where(Recurrence.status != "deleted").order_by(Recurrence.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Recurrence.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_recurrence(db: Session, recurrence_id: UUID, current_user: User) -> Recurrence:
    item = db.get(Recurrence, recurrence_id)
    if item is None or item.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recorrencia nao encontrada.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Recorrencia fora do escopo.")
    return item


def create_recurrence(db: Session, data: RecurrenceCreate, current_user: User) -> Recurrence:
    item = Recurrence(company_id=resolve_company_id(current_user, data.company_id), **data.model_dump(exclude={"company_id"}))
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_recurrence(
    db: Session,
    recurrence_id: UUID,
    data: RecurrenceUpdate,
    current_user: User,
) -> Recurrence:
    item = get_recurrence(db, recurrence_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_recurrence(db: Session, recurrence_id: UUID, current_user: User) -> None:
    item = get_recurrence(db, recurrence_id, current_user)
    item.status = "deleted"
    db.add(item)
    db.commit()
