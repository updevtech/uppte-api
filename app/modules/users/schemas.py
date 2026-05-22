from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.core.permissions import RoleCode


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)
    phone: str | None = None
    company_id: UUID | None = None
    role: RoleCode = RoleCode.ATTENDANT


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID | None
    name: str
    email: EmailStr
    phone: str | None
    role: str
    status: str
    email_verified_at: datetime | None


class UserUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
