from uuid import UUID

from pydantic import BaseModel, ConfigDict


class BranchCreate(BaseModel):
    company_id: UUID
    name: str
    city: str | None = None


class BranchRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    name: str
    city: str | None
    status: str
