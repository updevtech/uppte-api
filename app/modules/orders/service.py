from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.orders.models import Order, OrderItem
from app.modules.orders.schemas import OrderCreate, OrderItemCreate, OrderItemUpdate, OrderUpdate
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


def recalculate_order_total(db: Session, order: Order) -> None:
    total = sum(item.total for item in db.scalars(select(OrderItem).where(OrderItem.order_id == order.id)))
    order.total = total
    db.add(order)


def list_order_items(db: Session, order_id: UUID, current_user: User) -> list[OrderItem]:
    order = get_order(db, order_id, current_user)
    return list(db.scalars(select(OrderItem).where(OrderItem.order_id == order.id).order_by(OrderItem.created_at)))


def get_order_item(db: Session, order_id: UUID, item_id: UUID, current_user: User) -> OrderItem:
    order = get_order(db, order_id, current_user)
    item = db.get(OrderItem, item_id)
    if item is None or item.order_id != order.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item do pedido nao encontrado.")
    return item


def create_order_item(db: Session, order_id: UUID, data: OrderItemCreate, current_user: User) -> OrderItem:
    order = get_order(db, order_id, current_user)
    item = OrderItem(
        order_id=order.id,
        company_id=order.company_id,
        product_id=data.product_id,
        service_id=data.service_id,
        description=data.description,
        quantity=data.quantity,
        unit_price=data.unit_price,
        total=data.unit_price * data.quantity,
    )
    db.add(item)
    db.flush()
    recalculate_order_total(db, order)
    db.commit()
    db.refresh(item)
    return item


def update_order_item(
    db: Session,
    order_id: UUID,
    item_id: UUID,
    data: OrderItemUpdate,
    current_user: User,
) -> OrderItem:
    item = get_order_item(db, order_id, item_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    item.total = item.unit_price * item.quantity
    db.add(item)
    order = get_order(db, order_id, current_user)
    recalculate_order_total(db, order)
    db.commit()
    db.refresh(item)
    return item


def delete_order_item(db: Session, order_id: UUID, item_id: UUID, current_user: User) -> None:
    item = get_order_item(db, order_id, item_id, current_user)
    db.delete(item)
    order = get_order(db, order_id, current_user)
    recalculate_order_total(db, order)
    db.commit()
