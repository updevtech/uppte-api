from datetime import datetime, time
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AppointmentCreate(BaseModel):
    company_id: UUID | None = None
    branch_id: UUID | None = None
    customer_id: UUID | None = None
    pet_id: UUID | None = None
    service_id: UUID | None = None
    professional_id: UUID | None = None
    starts_at: datetime
    duration_minutes: int = 60
    estimated_price: Decimal = Decimal("0")
    notes: str | None = None


class AppointmentUpdate(BaseModel):
    branch_id: UUID | None = None
    customer_id: UUID | None = None
    pet_id: UUID | None = None
    service_id: UUID | None = None
    professional_id: UUID | None = None
    starts_at: datetime | None = None
    duration_minutes: int | None = None
    estimated_price: Decimal | None = None
    notes: str | None = None
    status: str | None = None


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    branch_id: UUID | None
    customer_id: UUID | None
    pet_id: UUID | None
    service_id: UUID | None
    professional_id: UUID | None
    starts_at: datetime
    duration_minutes: int
    estimated_price: Decimal
    notes: str | None
    status: str


class ScheduleAvailabilityCreate(BaseModel):
    company_id: UUID | None = None
    branch_id: UUID | None = None
    professional_id: UUID | None = None
    weekday: int
    starts_at: time
    ends_at: time


class ScheduleAvailabilityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    branch_id: UUID | None
    professional_id: UUID | None
    weekday: int
    starts_at: time
    ends_at: time
    status: str


class ScheduleBlockCreate(BaseModel):
    company_id: UUID | None = None
    branch_id: UUID | None = None
    professional_id: UUID | None = None
    starts_at: datetime
    ends_at: datetime
    reason: str | None = None


class ScheduleBlockRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    branch_id: UUID | None
    professional_id: UUID | None
    starts_at: datetime
    ends_at: datetime
    reason: str | None
    status: str
