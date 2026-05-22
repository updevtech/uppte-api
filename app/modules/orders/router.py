from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.orders import service
from app.modules.orders.schemas import (
    OrderCreate,
    OrderItemCreate,
    OrderItemRead,
    OrderItemUpdate,
    OrderRead,
    OrderUpdate,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("", response_model=list[OrderRead])
def list_orders(db: DbSession, current_user: CurrentUser) -> list[OrderRead]:
    return service.list_orders(db, current_user)


@router.post("", response_model=OrderRead, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate, db: DbSession, current_user: CurrentUser) -> OrderRead:
    return service.create_order(db, payload, current_user)


@router.get("/{order_id}", response_model=OrderRead)
def get_order(order_id: UUID, db: DbSession, current_user: CurrentUser) -> OrderRead:
    return service.get_order(db, order_id, current_user)


@router.patch("/{order_id}", response_model=OrderRead)
def update_order(
    order_id: UUID,
    payload: OrderUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> OrderRead:
    return service.update_order(db, order_id, payload, current_user)


@router.delete("/{order_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order(order_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_order(db, order_id, current_user)


@router.get("/{order_id}/items", response_model=list[OrderItemRead])
def list_order_items(order_id: UUID, db: DbSession, current_user: CurrentUser) -> list[OrderItemRead]:
    return service.list_order_items(db, order_id, current_user)


@router.post("/{order_id}/items", response_model=OrderItemRead, status_code=status.HTTP_201_CREATED)
def create_order_item(
    order_id: UUID,
    payload: OrderItemCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> OrderItemRead:
    return service.create_order_item(db, order_id, payload, current_user)


@router.patch("/{order_id}/items/{item_id}", response_model=OrderItemRead)
def update_order_item(
    order_id: UUID,
    item_id: UUID,
    payload: OrderItemUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> OrderItemRead:
    return service.update_order_item(db, order_id, item_id, payload, current_user)


@router.delete("/{order_id}/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_order_item(order_id: UUID, item_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_order_item(db, order_id, item_id, current_user)
