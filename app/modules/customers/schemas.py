from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class CustomerCreate(BaseModel):
    company_id: UUID | None = None
    name: str
    email: EmailStr | None = None
    phone: str | None = None
    lifecycle: str | None = None


class CustomerUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    lifecycle: str | None = None
    status: str | None = None


class CustomerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    name: str
    email: EmailStr | None
    phone: str | None
    lifecycle: str | None
    status: str
