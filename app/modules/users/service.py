from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import RoleCode, ensure_role, ensure_same_company_or_admin
from app.core.security import hash_password
from app.modules.users.models import User
from app.modules.users.schemas import UserCreate, UserUpdate


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email.lower()))


def list_users(db: Session, current_user: User) -> list[User]:
    query = select(User).order_by(User.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(User.company_id == current_user.company_id)
    return list(db.scalars(query))


def create_user(db: Session, data: UserCreate, current_user: User) -> User:
    ensure_role(current_user, {RoleCode.ADMIN_UPPET, RoleCode.OWNER, RoleCode.MANAGER})

    company_id = data.company_id
    if current_user.role != RoleCode.ADMIN_UPPET:
        company_id = current_user.company_id
        if data.role in {RoleCode.ADMIN_UPPET, RoleCode.OWNER}:
            raise_permission_error()
    elif data.role == RoleCode.ADMIN_UPPET:
        company_id = None

    ensure_same_company_or_admin(current_user, company_id)

    user = User(
        company_id=company_id,
        name=data.name,
        email=data.email.lower(),
        phone=data.phone,
        role=data.role.value,
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(user: User, data: UserUpdate, db: Session) -> User:
    if data.name is not None:
        user.name = data.name
    if data.phone is not None:
        user.phone = data.phone

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def raise_permission_error() -> None:
    from fastapi import HTTPException, status

    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Perfil nao permitido para este usuario.",
    )
