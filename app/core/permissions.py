from enum import StrEnum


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
