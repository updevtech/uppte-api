from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.customers.models import Customer
from app.modules.customers.schemas import CustomerCreate, CustomerUpdate
from app.modules.users.models import User


def list_customers(db: Session, current_user: User) -> list[Customer]:
    query = select(Customer).where(Customer.status != "deleted").order_by(Customer.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Customer.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_customer(db: Session, customer_id: UUID, current_user: User) -> Customer:
    customer = db.get(Customer, customer_id)
    if customer is None or customer.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cliente nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and customer.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cliente fora do escopo.")
    return customer


def create_customer(db: Session, data: CustomerCreate, current_user: User) -> Customer:
    customer = Customer(
        company_id=resolve_company_id(current_user, data.company_id),
        name=data.name,
        email=str(data.email) if data.email else None,
        phone=data.phone,
        lifecycle=data.lifecycle,
    )
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def update_customer(
    db: Session,
    customer_id: UUID,
    data: CustomerUpdate,
    current_user: User,
) -> Customer:
    customer = get_customer(db, customer_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(customer, field, str(value) if field == "email" and value else value)
    db.add(customer)
    db.commit()
    db.refresh(customer)
    return customer


def delete_customer(db: Session, customer_id: UUID, current_user: User) -> None:
    customer = get_customer(db, customer_id, current_user)
    customer.status = "deleted"
    db.add(customer)
    db.commit()
