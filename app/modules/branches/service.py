from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.branches.models import Branch
from app.modules.branches.schemas import BranchCreate


def list_branches(db: Session) -> list[Branch]:
    return list(db.scalars(select(Branch).order_by(Branch.created_at.desc())))


def create_branch(db: Session, data: BranchCreate) -> Branch:
    branch = Branch(company_id=data.company_id, name=data.name, city=data.city)
    db.add(branch)
    db.commit()
    db.refresh(branch)
    return branch
