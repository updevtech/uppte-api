from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RecurrenceCreate(BaseModel):
    company_id: UUID | None = None
    customer_id: UUID | None = None
    pet_id: UUID | None = None
    product_id: UUID | None = None
    frequency: str = "monthly"
    next_billing_date: date | None = None
    value: Decimal = Decimal("0")


class RecurrenceUpdate(BaseModel):
    customer_id: UUID | None = None
    pet_id: UUID | None = None
    product_id: UUID | None = None
    frequency: str | None = None
    next_billing_date: date | None = None
    value: Decimal | None = None
    status: str | None = None


class RecurrenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    customer_id: UUID | None
    pet_id: UUID | None
    product_id: UUID | None
    frequency: str
    next_billing_date: date | None
    value: Decimal
    status: str
