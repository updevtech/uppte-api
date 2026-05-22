from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, IdMixin, TimestampMixin


class Company(Base, IdMixin, TimestampMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(160), nullable=False)
    document: Mapped[str | None] = mapped_column(String(32), unique=True)
    plan: Mapped[str] = mapped_column(String(40), default="Growth", nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="active", nullable=False)
