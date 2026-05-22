from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProductCreate(BaseModel):
    company_id: UUID | None = None
    name: str
    category: str | None = None
    stock: int = 0
    minimum_stock: int = 0
    price: Decimal = Decimal("0")


class ProductUpdate(BaseModel):
    name: str | None = None
    category: str | None = None
    stock: int | None = None
    minimum_stock: int | None = None
    price: Decimal | None = None
    status: str | None = None


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    company_id: UUID
    name: str
    category: str | None
    stock: int
    minimum_stock: int
    price: Decimal
    status: str
