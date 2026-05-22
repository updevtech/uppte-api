from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.appointments.models import Appointment
from app.modules.appointments.schemas import AppointmentCreate, AppointmentUpdate
from app.modules.users.models import User


def list_appointments(db: Session, current_user: User) -> list[Appointment]:
    query = select(Appointment).where(Appointment.status != "deleted").order_by(Appointment.starts_at.desc())
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(Appointment.company_id == current_user.company_id)
    return list(db.scalars(query))


def get_appointment(db: Session, appointment_id: UUID, current_user: User) -> Appointment:
    item = db.get(Appointment, appointment_id)
    if item is None or item.status == "deleted":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agendamento nao encontrado.")
    if current_user.role != RoleCode.ADMIN_UPPET and item.company_id != current_user.company_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Agendamento fora do escopo.")
    return item


def create_appointment(db: Session, data: AppointmentCreate, current_user: User) -> Appointment:
    item = Appointment(
        company_id=resolve_company_id(current_user, data.company_id),
        **data.model_dump(exclude={"company_id"}),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_appointment(
    db: Session,
    appointment_id: UUID,
    data: AppointmentUpdate,
    current_user: User,
) -> Appointment:
    item = get_appointment(db, appointment_id, current_user)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete_appointment(db: Session, appointment_id: UUID, current_user: User) -> None:
    item = get_appointment(db, appointment_id, current_user)
    item.status = "deleted"
    db.add(item)
    db.commit()
