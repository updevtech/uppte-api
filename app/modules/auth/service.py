from datetime import timedelta

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_opaque_token,
    hash_password,
    hash_token,
    utcnow,
    verify_password,
)
from app.modules.audit.service import log_event
from app.modules.auth.models import EmailVerificationToken, PasswordResetToken, UserSession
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
    log_event(
        db,
        action="auth.signup",
        resource_type="user",
        actor_user_id=user.id,
        company_id=company.id,
        resource_id=str(user.id),
    )
    db.commit()
    db.refresh(user)
    return user


def create_session(
    db: Session,
    user: User,
    *,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[str, str]:
    access_token = create_access_token(
        user.id,
        {"role": user.role, "company_id": str(user.company_id)},
    )
    refresh_token = create_opaque_token()
    session = UserSession(
        user_id=user.id,
        refresh_token_hash=hash_token(refresh_token),
        user_agent=user_agent,
        ip_address=ip_address,
        expires_at=utcnow() + timedelta(days=settings.refresh_token_expire_days),
    )
    db.add(session)
    log_event(
        db,
        action="auth.session.created",
        resource_type="session",
        actor_user_id=user.id,
        company_id=user.company_id,
    )
    db.commit()
    return access_token, refresh_token


def authenticate(db: Session, data: LoginRequest) -> User:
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

    return user


def login(
    db: Session,
    data: LoginRequest,
    *,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> tuple[User, str, str]:
    user = authenticate(db, data)
    access_token, refresh_token = create_session(
        db,
        user,
        user_agent=user_agent,
        ip_address=ip_address,
    )
    return user, access_token, refresh_token


def refresh(db: Session, refresh_token: str) -> tuple[User, str, str]:
    session = db.scalar(
        select(UserSession).where(UserSession.refresh_token_hash == hash_token(refresh_token)),
    )
    if session is None or session.revoked_at is not None or session.expires_at <= utcnow():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token invalido.",
        )

    user = db.get(User, session.user_id)
    if user is None or user.status != "active":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessao invalida.",
        )

    session.revoked_at = utcnow()
    access_token, new_refresh_token = create_session(db, user)
    return user, access_token, new_refresh_token


def logout(db: Session, refresh_token: str, current_user: User) -> None:
    session = db.scalar(
        select(UserSession).where(UserSession.refresh_token_hash == hash_token(refresh_token)),
    )
    if session and session.user_id == current_user.id and session.revoked_at is None:
        session.revoked_at = utcnow()
        log_event(
            db,
            action="auth.logout",
            resource_type="session",
            actor_user_id=current_user.id,
            company_id=current_user.company_id,
            resource_id=str(session.id),
        )
        db.commit()


def request_password_reset(db: Session, email: str) -> str | None:
    user = get_user_by_email(db, email)
    if user is None:
        return None

    token = create_opaque_token()
    reset_token = PasswordResetToken(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=utcnow() + timedelta(minutes=30),
    )
    db.add(reset_token)
    log_event(
        db,
        action="auth.password_reset.requested",
        resource_type="user",
        actor_user_id=user.id,
        company_id=user.company_id,
    )
    db.commit()
    return token


def reset_password(db: Session, token: str, password: str) -> None:
    reset_token = db.scalar(
        select(PasswordResetToken).where(PasswordResetToken.token_hash == hash_token(token)),
    )
    if (
        reset_token is None
        or reset_token.used_at is not None
        or reset_token.expires_at <= utcnow()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token de recuperacao invalido ou expirado.",
        )

    user = db.get(User, reset_token.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario invalido.")

    user.password_hash = hash_password(password)
    reset_token.used_at = utcnow()
    db.query(UserSession).filter(UserSession.user_id == user.id).update(
        {UserSession.revoked_at: utcnow()},
    )
    log_event(
        db,
        action="auth.password_reset.completed",
        resource_type="user",
        actor_user_id=user.id,
        company_id=user.company_id,
    )
    db.commit()


def create_email_verification(db: Session, user: User) -> str:
    token = create_opaque_token()
    verification = EmailVerificationToken(
        user_id=user.id,
        token_hash=hash_token(token),
        expires_at=utcnow() + timedelta(days=2),
    )
    db.add(verification)
    db.commit()
    return token


def verify_email(db: Session, token: str) -> None:
    verification = db.scalar(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token_hash == hash_token(token),
        ),
    )
    if (
        verification is None
        or verification.used_at is not None
        or verification.expires_at <= utcnow()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Token de verificacao invalido ou expirado.",
        )

    user = db.get(User, verification.user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario invalido.")

    user.email_verified_at = utcnow()
    verification.used_at = utcnow()
    log_event(
        db,
        action="auth.email_verified",
        resource_type="user",
        actor_user_id=user.id,
        company_id=user.company_id,
    )
    db.commit()
