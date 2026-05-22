from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str | None = None
    company_id: UUID | None = None
    role: str = "owner"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID | None
    name: str
    email: EmailStr
    phone: str | None
    role: str
    status: str


class UserUpdate(BaseModel):
    name: str | None = None
    phone: str | None = None
