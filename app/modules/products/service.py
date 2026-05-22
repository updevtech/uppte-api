from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.products.models import Product
from app.modules.products.schemas import ProductCreate, ProductUpdate
from app.modules.users.models import User


def list_products(db: Session, current_user: User) -> list[Product]:
    query = select(Product).where(Product.status != "deleted").order_by(Product.created_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Product.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_product(db: Session, product_id: UUID, current_user: User) -> Product:
    product = db.get(Product, product_id)
    if product is None or product.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and product.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Produto fora do escopo.")
    return product


def create_product(db: Session, data: ProductCreate, current_user: User) -> Product:
    product = Product(
        company_id=resolve_company_id(current_user, data.company_id),
        name=data.name,
        category=data.category,
        stock=data.stock,
        minimum_stock=data.minimum_stock,
        price=data.price,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def update_product(db: Session, product_id: UUID, data: ProductUpdate, current_user: User) -> Product:
    product = get_product(db, product_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


def delete_product(db: Session, product_id: UUID, current_user: User) -> None:
    product = get_product(db, product_id, current_user)
    product.status = "deleted"
    db.add(product)
    db.commit()
