from datetime import date
from decimal import Decimal
from uuid import UUID

from sqlalchemy import Date, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class Recurrence(Base, IdMixin, TimestampMixin):
    __tablename__ = "recurrences"

    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    customer_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("customers.id"), index=True)
    pet_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("pets.id"), index=True)
    product_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("products.id"), index=True)
    frequency: Mapped[str] = mapped_column(String(60), default="monthly")
    next_billing_date: Mapped[date | None] = mapped_column(Date)
    value: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    status: Mapped[str] = mapped_column(String(40), default="active")
