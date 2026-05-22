from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import RoleCode, ensure_role, ensure_same_company_or_admin
from app.modules.branches.models import Branch
from app.modules.branches.schemas import BranchCreate
from app.modules.users.models import User


def list_branches(db: Session, current_user: User) -> list[Branch]:
    query = select(Branch).order_by(Branch.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Branch.company_id == current_user.company_id)
    return list(db.scalars(query))


def create_branch(db: Session, data: BranchCreate, current_user: User) -> Branch:
    ensure_role(current_user, {RoleCode.ADMIN_UPPET, RoleCode.OWNER, RoleCode.MANAGER})
    ensure_same_company_or_admin(current_user, data.company_id)

    branch = Branch(company_id=data.company_id, name=data.name, city=data.city)
    db.add(branch)
    db.commit()
    db.refresh(branch)
    return branch
