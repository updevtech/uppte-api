from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.customers import service
from app.modules.customers.schemas import CustomerCreate, CustomerRead, CustomerUpdate

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=list[CustomerRead])
def list_customers(db: DbSession, current_user: CurrentUser) -> list[CustomerRead]:
    return service.list_customers(db, current_user)


@router.post("", response_model=CustomerRead, status_code=status.HTTP_201_CREATED)
def create_customer(
    payload: CustomerCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> CustomerRead:
    return service.create_customer(db, payload, current_user)


@router.get("/{customer_id}", response_model=CustomerRead)
def get_customer(customer_id: UUID, db: DbSession, current_user: CurrentUser) -> CustomerRead:
    return service.get_customer(db, customer_id, current_user)


@router.patch("/{customer_id}", response_model=CustomerRead)
def update_customer(
    customer_id: UUID,
    payload: CustomerUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> CustomerRead:
    return service.update_customer(db, customer_id, payload, current_user)


@router.delete("/{customer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer(customer_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_customer(db, customer_id, current_user)
