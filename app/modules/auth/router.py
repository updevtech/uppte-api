from fastapi import APIRouter, Depends, Request, status

from app.common.deps import CurrentUser, DbSession
from app.common.rate_limit import rate_limit
from app.core.config import settings
from app.modules.auth import service
from app.modules.auth.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    LogoutRequest,
    MessageResponse,
    RefreshTokenRequest,
    ResetPasswordRequest,
    SignupRequest,
    TokenResponse,
    VerifyEmailRequest,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/signup",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(max_attempts=5, window_seconds=300))],
)
def signup(payload: SignupRequest, db: DbSession, request: Request) -> TokenResponse:
    user = service.signup(db, payload)
    access_token, refresh_token = service.create_session(
        db,
        user,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user_id=user.id)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit(max_attempts=10, window_seconds=300))],
)
def login(payload: LoginRequest, db: DbSession, request: Request) -> TokenResponse:
    user, access_token, refresh_token = service.login(
        db,
        payload,
        user_agent=request.headers.get("user-agent"),
        ip_address=request.client.host if request.client else None,
    )
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user_id=user.id)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshTokenRequest, db: DbSession) -> TokenResponse:
    user, access_token, refresh_token = service.refresh(db, payload.refresh_token)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token, user_id=user.id)


@router.post("/logout", response_model=MessageResponse)
def logout(payload: LogoutRequest, db: DbSession, current_user: CurrentUser) -> MessageResponse:
    service.logout(db, payload.refresh_token, current_user)
    return MessageResponse(message="Sessao encerrada.")


@router.post(
    "/forgot-password",
    response_model=MessageResponse,
    dependencies=[Depends(rate_limit(max_attempts=5, window_seconds=300))],
)
def forgot_password(payload: ForgotPasswordRequest, db: DbSession) -> MessageResponse:
    token = service.request_password_reset(db, payload.email)
    local_suffix = f" Token local: {token}" if token and settings.environment == "local" else ""
    message = f"Se {payload.email} existir no UpPet, enviaremos instrucoes de recuperacao."
    return MessageResponse(
        message=f"{message}{local_suffix}",
    )


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest, db: DbSession) -> MessageResponse:
    service.reset_password(db, payload.token, payload.password)
    return MessageResponse(message="Senha atualizada.")


@router.post("/verify-email", response_model=MessageResponse)
def verify_email(payload: VerifyEmailRequest, db: DbSession) -> MessageResponse:
    service.verify_email(db, payload.token)
    return MessageResponse(message="Email verificado.")
