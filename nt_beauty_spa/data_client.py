from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Any

import requests

from nt_beauty_spa.data_access import Repository
from nt_beauty_spa.database import Appointment, Employee, Shift


class DataClient:
    def __init__(self, server_url: str | None, local_db: Path) -> None:
        self.server_url = server_url.strip("/") if server_url else None
        self.local_repo = Repository(local_db) if not server_url else None

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        if self.server_url:
            response = requests.get(f"{self.server_url}{path}", params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        raise RuntimeError("Server URL not configured")

    def _post(self, path: str, payload: dict[str, Any]) -> Any:
        if self.server_url:
            response = requests.post(f"{self.server_url}{path}", json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        raise RuntimeError("Server URL not configured")

    def _put(self, path: str, payload: dict[str, Any]) -> Any:
        if self.server_url:
            response = requests.put(f"{self.server_url}{path}", json=payload, timeout=10)
            response.raise_for_status()
            return response.json()
        raise RuntimeError("Server URL not configured")

    def _delete(self, path: str) -> Any:
        if self.server_url:
            response = requests.delete(f"{self.server_url}{path}", timeout=10)
            response.raise_for_status()
            return response.json()
        raise RuntimeError("Server URL not configured")

    def list_appointments(self) -> list[Appointment]:
        if self.server_url:
            data = self._get("/appointments")
            return [Appointment(**item) for item in data]
        return self.local_repo.list_appointments()

    def add_appointment(self, appointment: Appointment) -> Appointment:
        if self.server_url:
            data = self._post("/appointments", asdict(appointment))
            return Appointment(**data)
        return self.local_repo.add_appointment(appointment)

    def update_appointment(self, appointment_id: int, payload: dict[str, Any]) -> None:
        if self.server_url:
            self._put(f"/appointments/{appointment_id}", payload)
            return
        self.local_repo.update_appointment(appointment_id, payload)

    def delete_appointment(self, appointment_id: int) -> None:
        if self.server_url:
            self._delete(f"/appointments/{appointment_id}")
            return
        self.local_repo.delete_appointment(appointment_id)

    def list_employees(self) -> list[Employee]:
        if self.server_url:
            data = self._get("/employees")
            return [Employee(**item) for item in data]
        return self.local_repo.list_employees()

    def add_employee(self, employee: Employee) -> Employee:
        if self.server_url:
            data = self._post("/employees", asdict(employee))
            return Employee(**data)
        return self.local_repo.add_employee(employee)

    def update_employee(self, employee_id: int, payload: dict[str, Any]) -> None:
        if self.server_url:
            self._put(f"/employees/{employee_id}", payload)
            return
        self.local_repo.update_employee(employee_id, payload)

    def delete_employee(self, employee_id: int) -> None:
        if self.server_url:
            self._delete(f"/employees/{employee_id}")
            return
        self.local_repo.delete_employee(employee_id)

    def list_shifts(self, week_start: str) -> list[Shift]:
        if self.server_url:
            data = self._get("/shifts", params={"week_start": week_start})
            return [Shift(**item) for item in data]
        return self.local_repo.list_shifts_for_week(week_start)

    def add_shift(self, shift: Shift) -> Shift:
        if self.server_url:
            data = self._post("/shifts", asdict(shift))
            return Shift(**data)
        return self.local_repo.add_shift(shift)

    def update_shift(self, shift_id: int, payload: dict[str, Any]) -> None:
        if self.server_url:
            self._put(f"/shifts/{shift_id}", payload)
            return
        self.local_repo.update_shift(shift_id, payload)

    def delete_shift(self, shift_id: int) -> None:
        if self.server_url:
            self._delete(f"/shifts/{shift_id}")
            return
        self.local_repo.delete_shift(shift_id)
