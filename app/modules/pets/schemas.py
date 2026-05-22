from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PetCreate(BaseModel):
    company_id: UUID | None = None
    customer_id: UUID
    name: str
    species: str | None = None
    breed: str | None = None
    size: str | None = None


class PetUpdate(BaseModel):
    name: str | None = None
    species: str | None = None
    breed: str | None = None
    size: str | None = None
    status: str | None = None


class PetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    customer_id: UUID
    name: str
    species: str | None
    breed: str | None
    size: str | None
    status: str
