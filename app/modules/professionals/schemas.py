from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProfessionalCreate(BaseModel):
    company_id: UUID | None = None
    branch_id: UUID | None = None
    name: str
    role: str | None = None
    services: str | None = None
    schedule: str | None = None


class ProfessionalUpdate(BaseModel):
    branch_id: UUID | None = None
    name: str | None = None
    role: str | None = None
    services: str | None = None
    schedule: str | None = None
    status: str | None = None


class ProfessionalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    branch_id: UUID | None
    name: str
    role: str | None
    services: str | None
    schedule: str | None
    status: str
