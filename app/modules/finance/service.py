from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode, ensure_role
from app.modules.finance.models import FinanceEntry
from app.modules.finance.schemas import FinanceEntryCreate, FinanceEntryUpdate
from app.modules.users.models import User

finance_roles = {RoleCode.ADMIN_UPPET, RoleCode.OWNER, RoleCode.FINANCE}


def list_finance_entries(db: Session, current_user: User) -> list[FinanceEntry]:
    ensure_role(current_user, finance_roles)
    query = select(FinanceEntry).order_by(FinanceEntry.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(FinanceEntry.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_finance_entry(db: Session, entry_id: UUID, current_user: User) -> FinanceEntry:
    ensure_role(current_user, finance_roles)
    item = db.get(FinanceEntry, entry_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lancamento nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Lancamento fora do escopo.")
    return item


def create_finance_entry(
    db: Session,
    data: FinanceEntryCreate,
    current_user: User,
) -> FinanceEntry:
    ensure_role(current_user, finance_roles)
    item = FinanceEntry(
        company_id=resolve_company_id(current_user, data.company_id),
        **data.model_dump(exclude={"company_id"}),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_finance_entry(
    db: Session,
    entry_id: UUID,
    data: FinanceEntryUpdate,
    current_user: User,
) -> FinanceEntry:
    item = get_finance_entry(db, entry_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
