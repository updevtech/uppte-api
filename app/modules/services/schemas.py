from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class PetServiceCreate(BaseModel):
    company_id: UUID | None = None
    name: str
    category: str | None = None
    duration_minutes: int = 60
    price: Decimal = Decimal("0")
    availability: str | None = None


class PetServiceUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    duration_minutes: int | None = None
    price: Decimal | None = None
    availability: str | None = None
    status: str | None = None


class PetServiceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    name: str
    category: str | None
    duration_minutes: int
    price: Decimal
    availability: str | None
    status: str
