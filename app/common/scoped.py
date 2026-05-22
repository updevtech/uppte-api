from uuid import UUID

from app.core.permissions import RoleCode, ensure_same_company_or_admin
from app.modules.users.models import User


def resolve_company_id(current_user: User, requested_company_id: UUID | None = None) -> UUID:
    if current_user.role == RoleCode.ADMIN_UPPET and requested_company_id is not None:
        return requested_company_id
    if current_user.company_id is None:
        raise ValueError("Usuario sem empresa ativa.")
    if requested_company_id is not None:
        ensure_same_company_or_admin(current_user, requested_company_id)
    return current_user.company_id
