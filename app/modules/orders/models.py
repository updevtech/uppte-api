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
