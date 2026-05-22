from datetime import datetime, time
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class Appointment(Base, IdMixin, TimestampMixin):
    __tablename__ = "appointments"

    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    branch_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("branches.id"), index=True)
    customer_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("customers.id"), index=True)
    pet_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("pets.id"), index=True)
    service_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("pet_services.id"), index=True)
    professional_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("professionals.id"), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(default=60)
    estimated_price: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    notes: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(40), default="scheduled")


class ScheduleAvailability(Base, IdMixin, TimestampMixin):
    __tablename__ = "schedule_availability"

    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    branch_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("branches.id"), index=True)
    professional_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("professionals.id"), index=True)
    weekday: Mapped[int] = mapped_column(nullable=False)
    starts_at: Mapped[time] = mapped_column(nullable=False)
    ends_at: Mapped[time] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="active")


class ScheduleBlock(Base, IdMixin, TimestampMixin):
    __tablename__ = "schedule_blocks"

    company_id: Mapped[UUID] = mapped_column(PgUUID(as_uuid=True), ForeignKey("companies.id"), index=True)
    branch_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("branches.id"), index=True)
    professional_id: Mapped[UUID | None] = mapped_column(PgUUID(as_uuid=True), ForeignKey("professionals.id"), index=True)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    ends_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(180))
    status: Mapped[str] = mapped_column(String(40), default="active")
