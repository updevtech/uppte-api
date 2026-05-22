from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.companies.models import Company
from app.modules.companies.schemas import CompanyCreate


def list_companies(db: Session) -> list[Company]:
    return list(db.scalars(select(Company).order_by(Company.created_at.desc())))


def create_company(db: Session, data: CompanyCreate) -> Company:
    company = Company(name=data.name, document=data.document, plan=data.plan)
    db.add(company)
    db.commit()
    db.refresh(company)
    return company
