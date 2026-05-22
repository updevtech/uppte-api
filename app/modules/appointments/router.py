from uuid import UUID

from fastapi import APIRouter, status

from app.common.deps import CurrentUser, DbSession
from app.modules.appointments import service
from app.modules.appointments.schemas import (
    AppointmentCreate,
    AppointmentRead,
    AppointmentUpdate,
    ScheduleAvailabilityCreate,
    ScheduleAvailabilityRead,
    ScheduleBlockCreate,
    ScheduleBlockRead,
)

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("", response_model=list[AppointmentRead])
def list_appointments(db: DbSession, current_user: CurrentUser) -> list[AppointmentRead]:
    return service.list_appointments(db, current_user)


@router.post("", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def create_appointment(
    payload: AppointmentCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> AppointmentRead:
    return service.create_appointment(db, payload, current_user)


@router.get("/availability", response_model=list[ScheduleAvailabilityRead])
def list_availability(db: DbSession, current_user: CurrentUser) -> list[ScheduleAvailabilityRead]:
    return service.list_availability(db, current_user)


@router.post("/availability", response_model=ScheduleAvailabilityRead, status_code=status.HTTP_201_CREATED)
def create_availability(
    payload: ScheduleAvailabilityCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ScheduleAvailabilityRead:
    return service.create_availability(db, payload, current_user)


@router.get("/blocks", response_model=list[ScheduleBlockRead])
def list_blocks(db: DbSession, current_user: CurrentUser) -> list[ScheduleBlockRead]:
    return service.list_blocks(db, current_user)


@router.post("/blocks", response_model=ScheduleBlockRead, status_code=status.HTTP_201_CREATED)
def create_block(
    payload: ScheduleBlockCreate,
    db: DbSession,
    current_user: CurrentUser,
) -> ScheduleBlockRead:
    return service.create_block(db, payload, current_user)


@router.get("/{appointment_id}", response_model=AppointmentRead)
def get_appointment(
    appointment_id: UUID,
    db: DbSession,
    current_user: CurrentUser,
) -> AppointmentRead:
    return service.get_appointment(db, appointment_id, current_user)


@router.patch("/{appointment_id}", response_model=AppointmentRead)
def update_appointment(
    appointment_id: UUID,
    payload: AppointmentUpdate,
    db: DbSession,
    current_user: CurrentUser,
) -> AppointmentRead:
    return service.update_appointment(db, appointment_id, payload, current_user)


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_appointment(appointment_id: UUID, db: DbSession, current_user: CurrentUser) -> None:
    service.delete_appointment(db, appointment_id, current_user)
