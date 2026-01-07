from __future__ import annotations

import socket
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from nt_beauty_spa.data_access import Repository
from nt_beauty_spa.database import Appointment, Employee, Shift

DEFAULT_DB = Path.home() / ".nt_beauty_spa" / "spa.db"

app = FastAPI(title="NT Beauty Spa Scheduler")
repo = Repository(DEFAULT_DB)


class AppointmentPayload(BaseModel):
    date: str
    time: str
    customer_name: str
    customer_type: str
    service: str
    status: str
    notes: Optional[str] = None


class EmployeePayload(BaseModel):
    name: str
    active: bool = True


class ShiftPayload(BaseModel):
    employee_id: int
    week_start: str
    weekday: int
    shift_type: str


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/appointments")
async def list_appointments() -> list[Appointment]:
    return repo.list_appointments()


@app.post("/appointments")
async def create_appointment(payload: AppointmentPayload) -> Appointment:
    appointment = Appointment(id=None, **payload.dict())
    return repo.add_appointment(appointment)


@app.put("/appointments/{appointment_id}")
async def update_appointment(appointment_id: int, payload: AppointmentPayload) -> dict[str, str]:
    repo.update_appointment(appointment_id, payload.dict())
    return {"status": "updated"}


@app.delete("/appointments/{appointment_id}")
async def delete_appointment(appointment_id: int) -> dict[str, str]:
    repo.delete_appointment(appointment_id)
    return {"status": "deleted"}


@app.get("/employees")
async def list_employees() -> list[Employee]:
    return repo.list_employees()


@app.post("/employees")
async def create_employee(payload: EmployeePayload) -> Employee:
    employee = Employee(id=None, name=payload.name, active=payload.active)
    return repo.add_employee(employee)


@app.put("/employees/{employee_id}")
async def update_employee(employee_id: int, payload: EmployeePayload) -> dict[str, str]:
    repo.update_employee(employee_id, payload.dict())
    return {"status": "updated"}


@app.delete("/employees/{employee_id}")
async def delete_employee(employee_id: int) -> dict[str, str]:
    repo.delete_employee(employee_id)
    return {"status": "deleted"}


@app.get("/shifts")
async def list_shifts(week_start: str) -> list[Shift]:
    return repo.list_shifts_for_week(week_start)


@app.post("/shifts")
async def create_shift(payload: ShiftPayload) -> Shift:
    ensure_shift_type(payload.shift_type)
    shift = Shift(id=None, **payload.dict())
    return repo.add_shift(shift)


@app.put("/shifts/{shift_id}")
async def update_shift(shift_id: int, payload: ShiftPayload) -> dict[str, str]:
    ensure_shift_type(payload.shift_type)
    repo.update_shift(shift_id, payload.dict())
    return {"status": "updated"}


@app.delete("/shifts/{shift_id}")
async def delete_shift(shift_id: int) -> dict[str, str]:
    repo.delete_shift(shift_id)
    return {"status": "deleted"}


@app.get("/info")
async def server_info() -> dict[str, str]:
    return {"local_address": _guess_local_ip()}


def _guess_local_ip() -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    finally:
        sock.close()


def ensure_shift_type(shift_type: str) -> None:
    allowed = {"morning", "afternoon", "off"}
    if shift_type not in allowed:
        raise HTTPException(status_code=400, detail="shift_type must be morning, afternoon, or off")
