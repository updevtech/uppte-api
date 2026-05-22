from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import RoleCode, ensure_role
from app.modules.companies.models import Company
from app.modules.companies.schemas import CompanyCreate
from app.modules.users.models import User


def list_companies(db: Session, current_user: User) -> list[Company]:
    query = select(Company).order_by(Company.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Company.id == current_user.company_id)
    return list(db.scalars(query))


def create_company(db: Session, data: CompanyCreate, current_user: User) -> Company:
    ensure_role(current_user, {RoleCode.ADMIN_UPPET})
    company = Company(name=data.name, document=data.document, plan=data.plan)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company
