from __future__ import annotations

from pathlib import Path
from typing import Any

from nt_beauty_spa.database import Appointment, Employee, Shift, fetch_all, get_connection, init_db


class Repository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        init_db(db_path)

    def list_appointments(self) -> list[Appointment]:
        conn = get_connection(self.db_path)
        rows = fetch_all(conn, "SELECT * FROM appointments ORDER BY date, time")
        conn.close()
        return [
            Appointment(
                id=row["id"],
                date=row["date"],
                time=row["time"],
                customer_name=row["customer_name"],
                customer_type=row["customer_type"],
                service=row["service"],
                status=row["status"],
                notes=row["notes"],
            )
            for row in rows
        ]

    def add_appointment(self, data: Appointment) -> Appointment:
        conn = get_connection(self.db_path)
        with conn:
            cur = conn.execute(
                """
                INSERT INTO appointments (date, time, customer_name, customer_type, service, status, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data.date,
                    data.time,
                    data.customer_name,
                    data.customer_type,
                    data.service,
                    data.status,
                    data.notes,
                ),
            )
        appointment_id = cur.lastrowid
        conn.close()
        return Appointment(
            id=appointment_id,
            date=data.date,
            time=data.time,
            customer_name=data.customer_name,
            customer_type=data.customer_type,
            service=data.service,
            status=data.status,
            notes=data.notes,
        )

    def update_appointment(self, appointment_id: int, payload: dict[str, Any]) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute(
                """
                UPDATE appointments
                SET date = ?, time = ?, customer_name = ?, customer_type = ?, service = ?, status = ?, notes = ?
                WHERE id = ?
                """,
                (
                    payload["date"],
                    payload["time"],
                    payload["customer_name"],
                    payload["customer_type"],
                    payload["service"],
                    payload["status"],
                    payload.get("notes"),
                    appointment_id,
                ),
            )
        conn.close()

    def delete_appointment(self, appointment_id: int) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        conn.close()

    def list_employees(self) -> list[Employee]:
        conn = get_connection(self.db_path)
        rows = fetch_all(conn, "SELECT * FROM employees ORDER BY name")
        conn.close()
        return [
            Employee(id=row["id"], name=row["name"], active=bool(row["active"]))
            for row in rows
        ]

    def add_employee(self, data: Employee) -> Employee:
        conn = get_connection(self.db_path)
        with conn:
            cur = conn.execute(
                "INSERT INTO employees (name, active) VALUES (?, ?)",
                (data.name, 1 if data.active else 0),
            )
        employee_id = cur.lastrowid
        conn.close()
        return Employee(id=employee_id, name=data.name, active=data.active)

    def update_employee(self, employee_id: int, payload: dict[str, Any]) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute(
                "UPDATE employees SET name = ?, active = ? WHERE id = ?",
                (payload["name"], 1 if payload["active"] else 0, employee_id),
            )
        conn.close()

    def delete_employee(self, employee_id: int) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
        conn.close()

    def list_shifts_for_week(self, week_start: str) -> list[Shift]:
        conn = get_connection(self.db_path)
        rows = fetch_all(
            conn,
            """
            SELECT * FROM shifts
            WHERE week_start = ?
            ORDER BY weekday, employee_id
            """,
            (week_start,),
        )
        conn.close()
        return [
            Shift(
                id=row["id"],
                employee_id=row["employee_id"],
                week_start=row["week_start"],
                weekday=row["weekday"],
                shift_type=row["shift_type"],
            )
            for row in rows
        ]

    def add_shift(self, data: Shift) -> Shift:
        conn = get_connection(self.db_path)
        with conn:
            cur = conn.execute(
                """
                INSERT INTO shifts (employee_id, week_start, weekday, shift_type)
                VALUES (?, ?, ?, ?)
                """,
                (data.employee_id, data.week_start, data.weekday, data.shift_type),
            )
        shift_id = cur.lastrowid
        conn.close()
        return Shift(
            id=shift_id,
            employee_id=data.employee_id,
            week_start=data.week_start,
            weekday=data.weekday,
            shift_type=data.shift_type,
        )

    def update_shift(self, shift_id: int, payload: dict[str, Any]) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute(
                """
                UPDATE shifts
                SET employee_id = ?, week_start = ?, weekday = ?, shift_type = ?
                WHERE id = ?
                """,
                (
                    payload["employee_id"],
                    payload["week_start"],
                    payload["weekday"],
                    payload["shift_type"],
                    shift_id,
                ),
            )
        conn.close()

    def delete_shift(self, shift_id: int) -> None:
        conn = get_connection(self.db_path)
        with conn:
            conn.execute("DELETE FROM shifts WHERE id = ?", (shift_id,))
        conn.close()
