from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.orders.models import Order
from app.modules.orders.schemas import OrderCreate, OrderUpdate
from app.modules.users.models import User


def list_orders(db: Session, current_user: User) -> list[Order]:
    query = select(Order).where(Order.status != "deleted").order_by(Order.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Order.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_order(db: Session, order_id: UUID, current_user: User) -> Order:
    item = db.get(Order, order_id)
    if item is None or item.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Pedido nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Pedido fora do escopo.")
    return item


def create_order(db: Session, data: OrderCreate, current_user: User) -> Order:
    item = Order(company_id=resolve_company_id(current_user, data.company_id), **data.model_dump(exclude={"company_id"}))
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_order(db: Session, order_id: UUID, data: OrderUpdate, current_user: User) -> Order:
    item = get_order(db, order_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_order(db: Session, order_id: UUID, current_user: User) -> None:
    item = get_order(db, order_id, current_user)
    item.status = "deleted"
    db.add(item)
    db.commit()
