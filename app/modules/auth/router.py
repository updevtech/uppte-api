from fastapi import APIRouter, status

from app.common.deps import DbSession
from app.modules.auth import service
from app.modules.auth.schemas import (
    ForgotPasswordRequest,
    LoginRequest,
    MessageResponse,
    SignupRequest,
    TokenResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(payload: SignupRequest, db: DbSession) -> TokenResponse:
    user = service.signup(db, payload)
    token = service.login(db, LoginRequest(email=user.email, password=payload.password))
    return TokenResponse(access_token=token, user_id=user.id)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    token = service.login(db, payload)
    from app.modules.users.service import get_user_by_email

    user = get_user_by_email(db, payload.email)
    if user is None:
        raise RuntimeError("Authenticated user was not found.")
    return TokenResponse(access_token=token, user_id=user.id)


@router.post("/forgot-password", response_model=MessageResponse)
def forgot_password(payload: ForgotPasswordRequest) -> MessageResponse:
    return MessageResponse(
        message=f"Se {payload.email} existir no UpPet, enviaremos instrucoes de recuperacao.",
    )
