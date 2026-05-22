from decimal import Decimal
from uuid import UUID

from sqlalchemy import ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class Order(Base, IdMixin, TimestampMixin):
    __tablename__ = "orders"

    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    branch_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("branches.id"), index=True)
    customer_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("customers.id"), index=True)
    channel: Mapped[str | None] = mapped_column(String(60))
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    payment_status: Mapped[str] = mapped_column(String(40), default="pending")
    fulfillment_status: Mapped[str] = mapped_column(String(40), default="new")
    status: Mapped[str] = mapped_column(String(40), default="active")


class OrderItem(Base, IdMixin, TimestampMixin):
    __tablename__ = "order_items"

    order_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("orders.id"), index=True)
    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    product_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("products.id"), index=True)
    service_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("pet_services.id"), index=True)
    description: Mapped[str] = mapped_column(String(180), nullable=False)
    quantity: Mapped[int] = mapped_column(default=1)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
