"""orders schedule rules

Revision ID: 202605220004
Revises: 202605220003
Create Date: 2026-05-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202605220004"
down_revision: str | None = "202605220003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def id_columns() -> list[sa.Column]:
    return [
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "order_items",
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True)),
        sa.Column("service_id", postgresql.UUID(as_uuid=True)),
        sa.Column("description", sa.String(length=180), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("total", sa.Numeric(12, 2), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["service_id"], ["pet_services.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_order_items")),
    )
    op.create_index(op.f("ix_order_items_order_id"), "order_items", ["order_id"])
    op.create_index(op.f("ix_order_items_company_id"), "order_items", ["company_id"])
    op.create_index(op.f("ix_order_items_product_id"), "order_items", ["product_id"])
    op.create_index(op.f("ix_order_items_service_id"), "order_items", ["service_id"])

    op.create_table(
        "schedule_availability",
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True)),
        sa.Column("professional_id", postgresql.UUID(as_uuid=True)),
        sa.Column("weekday", sa.Integer(), nullable=False),
        sa.Column("starts_at", sa.Time(), nullable=False),
        sa.Column("ends_at", sa.Time(), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["branch_id"], ["branches.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["professional_id"], ["professionals.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_schedule_availability")),
    )
    op.create_index(op.f("ix_schedule_availability_company_id"), "schedule_availability", ["company_id"])
    op.create_index(op.f("ix_schedule_availability_branch_id"), "schedule_availability", ["branch_id"])
    op.create_index(
        op.f("ix_schedule_availability_professional_id"),
        "schedule_availability",
        ["professional_id"],
    )

    op.create_table(
        "schedule_blocks",
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True)),
        sa.Column("professional_id", postgresql.UUID(as_uuid=True)),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("reason", sa.String(length=180)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["branch_id"], ["branches.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["professional_id"], ["professionals.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_schedule_blocks")),
    )
    op.create_index(op.f("ix_schedule_blocks_company_id"), "schedule_blocks", ["company_id"])
    op.create_index(op.f("ix_schedule_blocks_branch_id"), "schedule_blocks", ["branch_id"])
    op.create_index(op.f("ix_schedule_blocks_professional_id"), "schedule_blocks", ["professional_id"])


def downgrade() -> None:
    op.drop_index(op.f("ix_schedule_blocks_professional_id"), table_name="schedule_blocks")
    op.drop_index(op.f("ix_schedule_blocks_branch_id"), table_name="schedule_blocks")
    op.drop_index(op.f("ix_schedule_blocks_company_id"), table_name="schedule_blocks")
    op.drop_table("schedule_blocks")
    op.drop_index(op.f("ix_schedule_availability_professional_id"), table_name="schedule_availability")
    op.drop_index(op.f("ix_schedule_availability_branch_id"), table_name="schedule_availability")
    op.drop_index(op.f("ix_schedule_availability_company_id"), table_name="schedule_availability")
    op.drop_table("schedule_availability")
    op.drop_index(op.f("ix_order_items_service_id"), table_name="order_items")
    op.drop_index(op.f("ix_order_items_product_id"), table_name="order_items")
    op.drop_index(op.f("ix_order_items_company_id"), table_name="order_items")
    op.drop_index(op.f("ix_order_items_order_id"), table_name="order_items")
    op.drop_table("order_items")
