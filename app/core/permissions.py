from enum import StrEnum

from fastapi import HTTPException, status

from app.modules.users.models import User


class RoleCode(StrEnum):
    OWNER = "owner"
    MANAGER = "manager"
    ATTENDANT = "attendant"
    PROFESSIONAL = "professional"
    FINANCE = "finance"
    ADMIN_UPPET = "admin_uppet"


ROLE_LABELS: dict[RoleCode, str] = {
    RoleCode.OWNER: "Dono",
    RoleCode.MANAGER: "Gerente",
    RoleCode.ATTENDANT: "Atendente",
    RoleCode.PROFESSIONAL: "Profissional",
    RoleCode.FINANCE: "Financeiro",
    RoleCode.ADMIN_UPPET: "Admin UpPet",
}


def has_role(user: User, allowed_roles: set[RoleCode]) -> bool:
    return RoleCode(user.role) in allowed_roles


def ensure_role(user: User, allowed_roles: set[RoleCode]) -> None:
    if not has_role(user, allowed_roles):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuario sem permissao para esta acao.",
        )


def ensure_same_company_or_admin(user: User, company_id: object | None) -> None:
    if RoleCode(user.role) == RoleCode.ADMIN_UPPET:
        return
    if user.company_id is None or company_id != user.company_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Recurso fora do escopo da empresa do usuario.",
        )
