from datetime import timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.common.scoped import resolve_company_id
from app.core.permissions import RoleCode
from app.modules.appointments.models import Appointment, ScheduleAvailability, ScheduleBlock
from app.modules.appointments.schemas import (
    AppointmentCreate,
    AppointmentUpdate,
    ScheduleAvailabilityCreate,
    ScheduleBlockCreate,
)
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


def validate_schedule_conflict(
    db: Session,
    data: AppointmentCreate | AppointmentUpdate,
    current_user: User,
    appointment_id: UUID | None = None,
) -> None:
    if data.starts_at is None or data.professional_id is None:
        return

    duration = data.duration_minutes or 60
    starts_at = data.starts_at
    ends_at = starts_at + timedelta(minutes=duration)

    conflict_query = select(Appointment).where(
        Appointment.professional_id == data.professional_id,
        Appointment.status.notin_(["deleted", "cancelled"]),
        Appointment.starts_at < ends_at,
    )
    if current_user.role != RoleCode.ADMIN_UPPET:
        conflict_query = conflict_query.where(Appointment.company_id == current_user.company_id)
    if appointment_id is not None:
        conflict_query = conflict_query.where(Appointment.id != appointment_id)

    for existing in db.scalars(conflict_query):
        existing_ends_at = existing.starts_at + timedelta(minutes=existing.duration_minutes)
        if existing_ends_at > starts_at:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Profissional ja possui agendamento neste horario.",
            )

    block_query = select(ScheduleBlock).where(
        ScheduleBlock.status == "active",
        ScheduleBlock.starts_at < ends_at,
        ScheduleBlock.ends_at > starts_at,
        or_(
            ScheduleBlock.professional_id == data.professional_id,
            ScheduleBlock.professional_id.is_(None),
        ),
    )
    if current_user.role != RoleCode.ADMIN_UPPET:
        block_query = block_query.where(ScheduleBlock.company_id == current_user.company_id)

    if db.scalar(block_query):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Horario bloqueado na agenda.",
        )


def create_appointment(db: Session, data: AppointmentCreate, current_user: User) -> Appointment:
    validate_schedule_conflict(db, data, current_user)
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
    merged = AppointmentUpdate.model_validate(
        {
            "branch_id": item.branch_id,
            "customer_id": item.customer_id,
            "pet_id": item.pet_id,
            "service_id": item.service_id,
            "professional_id": item.professional_id,
            "starts_at": item.starts_at,
            "duration_minutes": item.duration_minutes,
            "estimated_price": item.estimated_price,
            "notes": item.notes,
            "status": item.status,
            **data.model_dump(exclude_unset=True),
        },
    )
    validate_schedule_conflict(db, merged, current_user, appointment_id)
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


def list_availability(db: Session, current_user: User) -> list[ScheduleAvailability]:
    query = select(ScheduleAvailability).where(ScheduleAvailability.status == "active")
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(ScheduleAvailability.company_id == current_user.company_id)
    return list(db.scalars(query.order_by(ScheduleAvailability.weekday, ScheduleAvailability.starts_at)))


def create_availability(
    db: Session,
    data: ScheduleAvailabilityCreate,
    current_user: User,
) -> ScheduleAvailability:
    if data.ends_at <= data.starts_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Horario final invalido.")
    item = ScheduleAvailability(
        company_id=resolve_company_id(current_user, data.company_id),
        **data.model_dump(exclude={"company_id"}),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def list_blocks(db: Session, current_user: User) -> list[ScheduleBlock]:
    query = select(ScheduleBlock).where(ScheduleBlock.status == "active")
    if current_user.role != RoleCode.ADMIN_UPPET:
        query = query.where(ScheduleBlock.company_id == current_user.company_id)
    return list(db.scalars(query.order_by(ScheduleBlock.starts_at.desc())))


def create_block(db: Session, data: ScheduleBlockCreate, current_user: User) -> ScheduleBlock:
    if data.ends_at <= data.starts_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Horario final invalido.")
    item = ScheduleBlock(
        company_id=resolve_company_id(current_user, data.company_id),
        **data.model_dump(exclude={"company_id"}),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return item
