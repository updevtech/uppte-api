from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.schemas import LoginRequest, SignupRequest
from app.modules.companies.models import Company
from app.modules.users.models import User
from app.modules.users.service import get_user_by_email


def signup(db: Session, data: SignupRequest) -> User:
    if get_user_by_email(db, data.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email ja cadastrado.",
        )

    company = Company(name=data.company_name, plan=data.plan)
    db.add(company)
    db.flush()

    user = User(
        company_id=company.id,
        name=data.owner_name,
        email=data.email.lower(),
        phone=data.phone,
        role="owner",
        password_hash=hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login(db: Session, data: LoginRequest) -> str:
    user = get_user_by_email(db, data.email)
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha invalidos.",
        )
    if user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario inativo ou bloqueado.",
        )

    return create_access_token(user.id, {"role": user.role, "company_id": str(user.company_id)})
