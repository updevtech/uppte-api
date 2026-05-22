from uuid import UUID

from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    owner_name: str
    company_name: str
    email: EmailStr
    phone: str | None = None
    password: str
    plan: str = "Growth"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class MessageResponse(BaseModel):
    message: str
