from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class FinanceEntryCreate(BaseModel):
    company_id: UUID | None = None
    source: str | None = None
    description: str
    amount: Decimal = Decimal("0")
    due_date: date | None = None


class FinanceEntryUpdate(BaseModel):
    source: str | None = None
    description: str | None = None
    amount: Decimal | None = None
    due_date: date | None = None
    status: str | None = None


class FinanceEntryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    source: str | None
    description: str
    amount: Decimal
    due_date: date | None
    status: str
