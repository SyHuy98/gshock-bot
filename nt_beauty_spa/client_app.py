from __future__ import annotations

import datetime as dt
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk

from nt_beauty_spa.data_client import DataClient
from nt_beauty_spa.database import Appointment, Employee, Shift

APP_DB = Path.home() / ".nt_beauty_spa" / "spa.db"


class SpaApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("NT Beauty Spa Scheduler")
        self.geometry("1050x650")
        self.resizable(True, True)

        self.client: DataClient | None = None
        self.server_url_var = tk.StringVar(value="")

        self._build_header()
        self._build_tabs()
        self._connect_data()

    def _build_header(self) -> None:
        frame = ttk.Frame(self, padding=12)
        frame.pack(fill=tk.X)

        ttk.Label(frame, text="Server URL (optional):").pack(side=tk.LEFT)
        ttk.Entry(frame, textvariable=self.server_url_var, width=40).pack(side=tk.LEFT, padx=8)
        ttk.Button(frame, text="Connect", command=self._connect_data).pack(side=tk.LEFT)
        ttk.Label(
            frame,
            text="Leave blank for local database on this machine.",
            foreground="#555",
        ).pack(side=tk.LEFT, padx=12)

    def _build_tabs(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)

        self.appointments_tab = ttk.Frame(notebook, padding=12)
        self.employees_tab = ttk.Frame(notebook, padding=12)
        self.shifts_tab = ttk.Frame(notebook, padding=12)

        notebook.add(self.appointments_tab, text="Lịch hẹn")
        notebook.add(self.employees_tab, text="Nhân viên")
        notebook.add(self.shifts_tab, text="Ca làm tuần")

        self._build_appointments_tab()
        self._build_employees_tab()
        self._build_shifts_tab()

    def _connect_data(self) -> None:
        url = self.server_url_var.get().strip()
        self.client = DataClient(url if url else None, APP_DB)
        self.refresh_all()

    def refresh_all(self) -> None:
        self._refresh_appointments()
        self._refresh_employees()
        self._refresh_shifts()

    def _build_appointments_tab(self) -> None:
        left = ttk.Frame(self.appointments_tab)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        columns = (
            "date",
            "time",
            "customer",
            "type",
            "service",
            "status",
            "notes",
        )
        self.appointment_tree = ttk.Treeview(left, columns=columns, show="headings", height=18)
        for col, label in zip(columns, [
            "Ngày",
            "Giờ",
            "Khách",
            "Loại",
            "Dịch vụ",
            "Trạng thái",
            "Ghi chú",
        ]):
            self.appointment_tree.heading(col, text=label)
            self.appointment_tree.column(col, width=120)
        self.appointment_tree.pack(fill=tk.BOTH, expand=True)
        self.appointment_tree.bind("<<TreeviewSelect>>", self._on_appointment_select)

        form = ttk.Frame(self.appointments_tab)
        form.pack(side=tk.RIGHT, fill=tk.Y, padx=12)

        self.appt_date = tk.StringVar(value=dt.date.today().isoformat())
        self.appt_time = tk.StringVar(value="09:00")
        self.appt_customer = tk.StringVar()
        self.appt_customer_type = tk.StringVar(value="Mới")
        self.appt_service = tk.StringVar()
        self.appt_status = tk.StringVar(value="Đặt lịch")
        self.appt_notes = tk.StringVar()

        fields = [
            ("Ngày", self.appt_date),
            ("Giờ", self.appt_time),
            ("Tên khách", self.appt_customer),
            ("Loại khách", self.appt_customer_type),
            ("Dịch vụ (nhập tên)", self.appt_service),
            ("Trạng thái", self.appt_status),
            ("Ghi chú", self.appt_notes),
        ]
        for label, var in fields:
            ttk.Label(form, text=label).pack(anchor=tk.W, pady=(8, 0))
            ttk.Entry(form, textvariable=var, width=30).pack(fill=tk.X)

        ttk.Button(form, text="Thêm lịch hẹn", command=self._add_appointment).pack(pady=8, fill=tk.X)
        ttk.Button(form, text="Cập nhật", command=self._update_appointment).pack(pady=4, fill=tk.X)
        ttk.Button(form, text="Xóa", command=self._delete_appointment).pack(pady=4, fill=tk.X)

    def _build_employees_tab(self) -> None:
        left = ttk.Frame(self.employees_tab)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.employee_tree = ttk.Treeview(left, columns=("name", "active"), show="headings", height=18)
        self.employee_tree.heading("name", text="Tên")
        self.employee_tree.heading("active", text="Hoạt động")
        self.employee_tree.column("name", width=200)
        self.employee_tree.column("active", width=100)
        self.employee_tree.pack(fill=tk.BOTH, expand=True)
        self.employee_tree.bind("<<TreeviewSelect>>", self._on_employee_select)

        form = ttk.Frame(self.employees_tab)
        form.pack(side=tk.RIGHT, fill=tk.Y, padx=12)

        self.emp_name = tk.StringVar()
        self.emp_active = tk.BooleanVar(value=True)

        ttk.Label(form, text="Tên nhân viên").pack(anchor=tk.W, pady=(8, 0))
        ttk.Entry(form, textvariable=self.emp_name, width=30).pack(fill=tk.X)
        ttk.Checkbutton(form, text="Đang làm việc", variable=self.emp_active).pack(anchor=tk.W, pady=6)

        ttk.Button(form, text="Thêm nhân viên", command=self._add_employee).pack(pady=8, fill=tk.X)
        ttk.Button(form, text="Cập nhật", command=self._update_employee).pack(pady=4, fill=tk.X)
        ttk.Button(form, text="Xóa", command=self._delete_employee).pack(pady=4, fill=tk.X)

    def _build_shifts_tab(self) -> None:
        top = ttk.Frame(self.shifts_tab)
        top.pack(fill=tk.X)

        self.week_start_var = tk.StringVar(value=self._current_week_start())
        ttk.Label(top, text="Tuần bắt đầu (YYYY-MM-DD)").pack(side=tk.LEFT)
        ttk.Entry(top, textvariable=self.week_start_var, width=14).pack(side=tk.LEFT, padx=6)
        ttk.Button(top, text="Tải lịch", command=self._refresh_shifts).pack(side=tk.LEFT)

        left = ttk.Frame(self.shifts_tab)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, pady=8)

        self.shift_tree = ttk.Treeview(
            left,
            columns=("employee", "weekday", "shift"),
            show="headings",
            height=16,
        )
        self.shift_tree.heading("employee", text="Nhân viên")
        self.shift_tree.heading("weekday", text="Thứ")
        self.shift_tree.heading("shift", text="Ca")
        self.shift_tree.column("employee", width=180)
        self.shift_tree.column("weekday", width=80)
        self.shift_tree.column("shift", width=120)
        self.shift_tree.pack(fill=tk.BOTH, expand=True)
        self.shift_tree.bind("<<TreeviewSelect>>", self._on_shift_select)

        form = ttk.Frame(self.shifts_tab)
        form.pack(side=tk.RIGHT, fill=tk.Y, padx=12)

        self.shift_employee = tk.StringVar()
        self.shift_weekday = tk.IntVar(value=0)
        self.shift_type = tk.StringVar(value="morning")

        ttk.Label(form, text="Nhân viên").pack(anchor=tk.W, pady=(8, 0))
        self.shift_employee_combo = ttk.Combobox(form, textvariable=self.shift_employee, state="readonly")
        self.shift_employee_combo.pack(fill=tk.X)

        ttk.Label(form, text="Thứ (0=CN .. 6=Thứ 7)").pack(anchor=tk.W, pady=(8, 0))
        ttk.Entry(form, textvariable=self.shift_weekday, width=10).pack(fill=tk.X)

        ttk.Label(form, text="Ca làm").pack(anchor=tk.W, pady=(8, 0))
        ttk.Combobox(
            form,
            textvariable=self.shift_type,
            values=["morning", "afternoon", "off"],
            state="readonly",
        ).pack(fill=tk.X)

        ttk.Button(form, text="Thêm ca", command=self._add_shift).pack(pady=8, fill=tk.X)
        ttk.Button(form, text="Cập nhật", command=self._update_shift).pack(pady=4, fill=tk.X)
        ttk.Button(form, text="Xóa", command=self._delete_shift).pack(pady=4, fill=tk.X)

    def _refresh_appointments(self) -> None:
        if not self.client:
            return
        self.appointment_tree.delete(*self.appointment_tree.get_children())
        for item in self.client.list_appointments():
            self.appointment_tree.insert(
                "",
                tk.END,
                iid=str(item.id),
                values=(
                    item.date,
                    item.time,
                    item.customer_name,
                    item.customer_type,
                    item.service,
                    item.status,
                    item.notes or "",
                ),
            )

    def _refresh_employees(self) -> None:
        if not self.client:
            return
        self.employee_tree.delete(*self.employee_tree.get_children())
        employees = self.client.list_employees()
        for emp in employees:
            self.employee_tree.insert(
                "",
                tk.END,
                iid=str(emp.id),
                values=(emp.name, "Có" if emp.active else "Không"),
            )
        self.shift_employee_combo["values"] = [f"{emp.id}:{emp.name}" for emp in employees]

    def _refresh_shifts(self) -> None:
        if not self.client:
            return
        week_start = self.week_start_var.get().strip()
        self.shift_tree.delete(*self.shift_tree.get_children())
        employees = {emp.id: emp.name for emp in self.client.list_employees()}
        for shift in self.client.list_shifts(week_start):
            employee_name = employees.get(shift.employee_id, str(shift.employee_id))
            self.shift_tree.insert(
                "",
                tk.END,
                iid=str(shift.id),
                values=(employee_name, shift.weekday, shift.shift_type),
            )

    def _on_appointment_select(self, event: tk.Event) -> None:
        selection = self.appointment_tree.selection()
        if not selection:
            return
        values = self.appointment_tree.item(selection[0], "values")
        self.appt_date.set(values[0])
        self.appt_time.set(values[1])
        self.appt_customer.set(values[2])
        self.appt_customer_type.set(values[3])
        self.appt_service.set(values[4])
        self.appt_status.set(values[5])
        self.appt_notes.set(values[6])

    def _on_employee_select(self, event: tk.Event) -> None:
        selection = self.employee_tree.selection()
        if not selection:
            return
        values = self.employee_tree.item(selection[0], "values")
        self.emp_name.set(values[0])
        self.emp_active.set(values[1] == "Có")

    def _on_shift_select(self, event: tk.Event) -> None:
        selection = self.shift_tree.selection()
        if not selection:
            return
        values = self.shift_tree.item(selection[0], "values")
        employee_id = self._employee_id_from_display(values[0])
        if employee_id:
            self.shift_employee.set(employee_id)
        self.shift_weekday.set(int(values[1]))
        self.shift_type.set(values[2])

    def _add_appointment(self) -> None:
        if not self.client:
            return
        appointment = Appointment(
            id=None,
            date=self.appt_date.get().strip(),
            time=self.appt_time.get().strip(),
            customer_name=self.appt_customer.get().strip(),
            customer_type=self.appt_customer_type.get().strip(),
            service=self.appt_service.get().strip(),
            status=self.appt_status.get().strip(),
            notes=self.appt_notes.get().strip() or None,
        )
        if not appointment.customer_name:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tên khách hàng.")
            return
        self.client.add_appointment(appointment)
        self._refresh_appointments()

    def _update_appointment(self) -> None:
        if not self.client:
            return
        selection = self.appointment_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn lịch hẹn", "Chọn lịch hẹn để cập nhật.")
            return
        appointment_id = int(selection[0])
        payload = {
            "date": self.appt_date.get().strip(),
            "time": self.appt_time.get().strip(),
            "customer_name": self.appt_customer.get().strip(),
            "customer_type": self.appt_customer_type.get().strip(),
            "service": self.appt_service.get().strip(),
            "status": self.appt_status.get().strip(),
            "notes": self.appt_notes.get().strip() or None,
        }
        self.client.update_appointment(appointment_id, payload)
        self._refresh_appointments()

    def _delete_appointment(self) -> None:
        if not self.client:
            return
        selection = self.appointment_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn lịch hẹn", "Chọn lịch hẹn để xóa.")
            return
        appointment_id = int(selection[0])
        self.client.delete_appointment(appointment_id)
        self._refresh_appointments()

    def _add_employee(self) -> None:
        if not self.client:
            return
        name = self.emp_name.get().strip()
        if not name:
            messagebox.showwarning("Thiếu thông tin", "Vui lòng nhập tên nhân viên.")
            return
        employee = Employee(id=None, name=name, active=self.emp_active.get())
        self.client.add_employee(employee)
        self._refresh_employees()

    def _update_employee(self) -> None:
        if not self.client:
            return
        selection = self.employee_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn nhân viên", "Chọn nhân viên để cập nhật.")
            return
        employee_id = int(selection[0])
        payload = {"name": self.emp_name.get().strip(), "active": self.emp_active.get()}
        self.client.update_employee(employee_id, payload)
        self._refresh_employees()

    def _delete_employee(self) -> None:
        if not self.client:
            return
        selection = self.employee_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn nhân viên", "Chọn nhân viên để xóa.")
            return
        employee_id = int(selection[0])
        self.client.delete_employee(employee_id)
        self._refresh_employees()

    def _add_shift(self) -> None:
        if not self.client:
            return
        employee_id = self._employee_id_from_display(self.shift_employee.get())
        if not employee_id:
            messagebox.showwarning("Thiếu thông tin", "Chọn nhân viên cho ca làm.")
            return
        shift = Shift(
            id=None,
            employee_id=employee_id,
            week_start=self.week_start_var.get().strip(),
            weekday=self.shift_weekday.get(),
            shift_type=self.shift_type.get(),
        )
        self.client.add_shift(shift)
        self._refresh_shifts()

    def _update_shift(self) -> None:
        if not self.client:
            return
        selection = self.shift_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn ca", "Chọn ca làm để cập nhật.")
            return
        shift_id = int(selection[0])
        employee_id = self._employee_id_from_display(self.shift_employee.get())
        payload = {
            "employee_id": employee_id,
            "week_start": self.week_start_var.get().strip(),
            "weekday": self.shift_weekday.get(),
            "shift_type": self.shift_type.get(),
        }
        self.client.update_shift(shift_id, payload)
        self._refresh_shifts()

    def _delete_shift(self) -> None:
        if not self.client:
            return
        selection = self.shift_tree.selection()
        if not selection:
            messagebox.showinfo("Chọn ca", "Chọn ca làm để xóa.")
            return
        shift_id = int(selection[0])
        self.client.delete_shift(shift_id)
        self._refresh_shifts()

    def _employee_id_from_display(self, value: str) -> int | None:
        if not value:
            return None
        if ":" in value:
            return int(value.split(":", 1)[0])
        return None

    def _current_week_start(self) -> str:
        today = dt.date.today()
        start = today - dt.timedelta(days=today.weekday() + 1 if today.weekday() != 6 else 0)
        return start.isoformat()


if __name__ == "__main__":
    app = SpaApp()
    app.mainloop()
