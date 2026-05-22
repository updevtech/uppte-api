"""business core

Revision ID: 202605220003
Revises: 202605220002
Create Date: 2026-05-22
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "202605220003"
down_revision: str | None = "202605220002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def id_columns() -> list[sa.Column]:
    return [
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    ]


def company_fk() -> sa.Column:
    return sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False)


def upgrade() -> None:
    op.create_table(
        "customers",
        company_fk(),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("email", sa.String(length=255)),
        sa.Column("phone", sa.String(length=32)),
        sa.Column("lifecycle", sa.String(length=60)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_customers")),
    )
    op.create_index(op.f("ix_customers_company_id"), "customers", ["company_id"])
    op.create_index(op.f("ix_customers_email"), "customers", ["email"])

    op.create_table(
        "products",
        company_fk(),
        sa.Column("name", sa.String(length=180), nullable=False),
        sa.Column("category", sa.String(length=80)),
        sa.Column("stock", sa.Integer(), nullable=False),
        sa.Column("minimum_stock", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_products")),
    )
    op.create_index(op.f("ix_products_company_id"), "products", ["company_id"])

    op.create_table(
        "pet_services",
        company_fk(),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("category", sa.String(length=80)),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("price", sa.Numeric(12, 2), nullable=False),
        sa.Column("availability", sa.String(length=120)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_pet_services")),
    )
    op.create_index(op.f("ix_pet_services_company_id"), "pet_services", ["company_id"])

    op.create_table(
        "professionals",
        company_fk(),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True)),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("role", sa.String(length=80)),
        sa.Column("services", sa.String(length=255)),
        sa.Column("schedule", sa.String(length=160)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["branch_id"], ["branches.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_professionals")),
    )
    op.create_index(op.f("ix_professionals_company_id"), "professionals", ["company_id"])
    op.create_index(op.f("ix_professionals_branch_id"), "professionals", ["branch_id"])

    op.create_table(
        "pets",
        company_fk(),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("species", sa.String(length=60)),
        sa.Column("breed", sa.String(length=80)),
        sa.Column("size", sa.String(length=40)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_pets")),
    )
    op.create_index(op.f("ix_pets_company_id"), "pets", ["company_id"])
    op.create_index(op.f("ix_pets_customer_id"), "pets", ["customer_id"])

    op.create_table(
        "orders",
        company_fk(),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True)),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True)),
        sa.Column("channel", sa.String(length=60)),
        sa.Column("total", sa.Numeric(12, 2), nullable=False),
        sa.Column("payment_status", sa.String(length=40), nullable=False),
        sa.Column("fulfillment_status", sa.String(length=40), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["branch_id"], ["branches.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_orders")),
    )
    op.create_index(op.f("ix_orders_company_id"), "orders", ["company_id"])
    op.create_index(op.f("ix_orders_branch_id"), "orders", ["branch_id"])
    op.create_index(op.f("ix_orders_customer_id"), "orders", ["customer_id"])

    op.create_table(
        "recurrences",
        company_fk(),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True)),
        sa.Column("pet_id", postgresql.UUID(as_uuid=True)),
        sa.Column("product_id", postgresql.UUID(as_uuid=True)),
        sa.Column("frequency", sa.String(length=60), nullable=False),
        sa.Column("next_billing_date", sa.Date()),
        sa.Column("value", sa.Numeric(12, 2), nullable=False),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_recurrences")),
    )
    op.create_index(op.f("ix_recurrences_company_id"), "recurrences", ["company_id"])
    op.create_index(op.f("ix_recurrences_customer_id"), "recurrences", ["customer_id"])
    op.create_index(op.f("ix_recurrences_pet_id"), "recurrences", ["pet_id"])
    op.create_index(op.f("ix_recurrences_product_id"), "recurrences", ["product_id"])

    op.create_table(
        "finance_entries",
        company_fk(),
        sa.Column("source", sa.String(length=80)),
        sa.Column("description", sa.String(length=180), nullable=False),
        sa.Column("amount", sa.Numeric(12, 2), nullable=False),
        sa.Column("due_date", sa.Date()),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_finance_entries")),
    )
    op.create_index(op.f("ix_finance_entries_company_id"), "finance_entries", ["company_id"])

    op.create_table(
        "appointments",
        company_fk(),
        sa.Column("branch_id", postgresql.UUID(as_uuid=True)),
        sa.Column("customer_id", postgresql.UUID(as_uuid=True)),
        sa.Column("pet_id", postgresql.UUID(as_uuid=True)),
        sa.Column("service_id", postgresql.UUID(as_uuid=True)),
        sa.Column("professional_id", postgresql.UUID(as_uuid=True)),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("estimated_price", sa.Numeric(12, 2), nullable=False),
        sa.Column("notes", sa.String(length=255)),
        sa.Column("status", sa.String(length=40), nullable=False),
        *id_columns(),
        sa.ForeignKeyConstraint(["branch_id"], ["branches.id"]),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"]),
        sa.ForeignKeyConstraint(["customer_id"], ["customers.id"]),
        sa.ForeignKeyConstraint(["pet_id"], ["pets.id"]),
        sa.ForeignKeyConstraint(["professional_id"], ["professionals.id"]),
        sa.ForeignKeyConstraint(["service_id"], ["pet_services.id"]),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_appointments")),
    )
    op.create_index(op.f("ix_appointments_company_id"), "appointments", ["company_id"])
    op.create_index(op.f("ix_appointments_branch_id"), "appointments", ["branch_id"])
    op.create_index(op.f("ix_appointments_customer_id"), "appointments", ["customer_id"])
    op.create_index(op.f("ix_appointments_pet_id"), "appointments", ["pet_id"])
    op.create_index(op.f("ix_appointments_service_id"), "appointments", ["service_id"])
    op.create_index(op.f("ix_appointments_professional_id"), "appointments", ["professional_id"])


def downgrade() -> None:
    for table, indexes in {
        "appointments": [
            "ix_appointments_professional_id",
            "ix_appointments_service_id",
            "ix_appointments_pet_id",
            "ix_appointments_customer_id",
            "ix_appointments_branch_id",
            "ix_appointments_company_id",
        ],
        "finance_entries": ["ix_finance_entries_company_id"],
        "recurrences": [
            "ix_recurrences_product_id",
            "ix_recurrences_pet_id",
            "ix_recurrences_customer_id",
            "ix_recurrences_company_id",
        ],
        "orders": ["ix_orders_customer_id", "ix_orders_branch_id", "ix_orders_company_id"],
        "pets": ["ix_pets_customer_id", "ix_pets_company_id"],
        "professionals": ["ix_professionals_branch_id", "ix_professionals_company_id"],
        "pet_services": ["ix_pet_services_company_id"],
        "products": ["ix_products_company_id"],
        "customers": ["ix_customers_email", "ix_customers_company_id"],
    }.items():
        for index in indexes:
            op.drop_index(op.f(index), table_name=table)
        op.drop_table(table)
