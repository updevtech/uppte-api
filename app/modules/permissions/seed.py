from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import ROLE_LABELS, RoleCode
from app.modules.permissions.models import Permission, Role, RolePermission

PERMISSIONS: dict[str, str] = {
    "dashboard.read": "Visualizar indicadores e resumo da operacao.",
    "appointments.manage": "Criar e editar agenda, disponibilidade e bloqueios.",
    "services.manage": "Criar e editar servicos.",
    "customers.manage": "Criar e editar clientes e pets.",
    "products.manage": "Criar e editar produtos e estoque.",
    "orders.manage": "Criar e editar pedidos.",
    "finance.read": "Visualizar financeiro.",
    "finance.manage": "Criar e editar lancamentos financeiros.",
    "settings.manage": "Alterar configuracoes da empresa.",
    "users.manage": "Convidar e gerenciar usuarios.",
    "platform.admin": "Administrar clientes e operacao global UpPet.",
}

ROLE_PERMISSIONS: dict[RoleCode, set[str]] = {
    RoleCode.OWNER: set(PERMISSIONS) - {"platform.admin"},
    RoleCode.MANAGER: {
        "dashboard.read",
        "appointments.manage",
        "services.manage",
        "customers.manage",
        "products.manage",
        "orders.manage",
        "users.manage",
    },
    RoleCode.ATTENDANT: {
        "dashboard.read",
        "appointments.manage",
        "customers.manage",
        "orders.manage",
    },
    RoleCode.PROFESSIONAL: {
        "dashboard.read",
        "appointments.manage",
    },
    RoleCode.FINANCE: {
        "dashboard.read",
        "orders.manage",
        "finance.read",
        "finance.manage",
    },
    RoleCode.ADMIN_UPPET: set(PERMISSIONS),
}


def seed_permissions(db: Session) -> None:
    permission_by_code: dict[str, Permission] = {}
    for code, description in PERMISSIONS.items():
        permission = db.scalar(select(Permission).where(Permission.code == code))
        if permission is None:
            permission = Permission(code=code, description=description)
            db.add(permission)
            db.flush()
        permission_by_code[code] = permission

    for role_code, label in ROLE_LABELS.items():
        role = db.scalar(select(Role).where(Role.code == role_code.value))
        if role is None:
            role = Role(
                code=role_code.value,
                label=label,
                scope="platform" if role_code == RoleCode.ADMIN_UPPET else "company",
            )
            db.add(role)
            db.flush()

        for permission_code in ROLE_PERMISSIONS[role_code]:
            permission = permission_by_code[permission_code]
            exists = db.scalar(
                select(RolePermission).where(
                    RolePermission.role_id == role.id,
                    RolePermission.permission_id == permission.id,
                ),
            )
            if exists is None:
                db.add(RolePermission(role_id=role.id, permission_id=permission.id))

    db.commit()
