from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.products import service
from app.modules.products.schemas import ProductCreate, ProductRead, ProductUpdate

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductRead])
def list_products(db: DbSession, current_user: CurrentUser) -> list[ProductRead]:
    return service.list_products(db, current_user)


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: DbSession, current_user: CurrentUser) -> ProductRead:
    return service.create_product(db, payload, current_user)


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: UUID, db: DbSession, current_user: CurrentUser) -> ProductRead:
    return service.get_product(db, product_id, current_user)


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: UUID,
    payload: ProductUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> ProductRead:
    return service.update_product(db, product_id, payload, current_user)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_product(db, product_id, current_user)
