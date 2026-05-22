from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class OrderCreate(BaseModel):
    company_id: UUID | None = None
    branch_id: UUID | None = None
    customer_id: UUID | None = None
    channel: str | None = None
    total: Decimal = Decimal("0")


class OrderUpdate(BaseModel):
    branch_id: UUID | None = None
    customer_id: UUID | None = None
    channel: str | None = None
    total: Decimal | None = None
    payment_status: str | None = None
    fulfillment_status: str | None = None
    status: str | None = None


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    branch_id: UUID | None
    customer_id: UUID | None
    channel: str | None
    total: Decimal
    payment_status: str
    fulfillment_status: str
    status: str


class OrderItemCreate(BaseModel):
    product_id: UUID | None = None
    service_id: UUID | None = None
    description: str
    quantity: int = 1
    unit_price: Decimal = Decimal("0")


class OrderItemUpdate(BaseModel):
    product_id: UUID | None = None
    service_id: UUID | None = None
    description: str | None = None
    quantity: int | None = None
    unit_price: Decimal | None = None


class OrderItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    order_id: UUID
    company_id: UUID
    product_id: UUID | None
    service_id: UUID | None
    description: str
    quantity: int
    unit_price: Decimal
    total: Decimal
