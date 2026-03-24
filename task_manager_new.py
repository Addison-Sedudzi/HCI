"""
Task Manager Application
========================
A simple, usable task management GUI built with CustomTkinter.

Course: CSM 357 – Human-Computer Interaction
University: Kwame Nkrumah University of Science and Technology
Department: Computer Science

HCI Principles Demonstrated:
1. Visibility of System Status – Status bar shows feedback on every action
2. Error Prevention – Empty/duplicate inputs are blocked with clear messages
3. Consistency and Standards – Uniform button styles, spacing, and familiar layout
4. Recognition Rather Than Recall – All tasks visible at all times; clear labels
5. User Control and Freedom – Users can add, delete, and toggle theme freely
6. Clear Feedback – Color-coded status messages (green for success, red for error)
7. Minimalist Design – Single-screen, clean layout with no clutter
"""

import customtkinter as ctk
from tkinter import messagebox
import datetime
import calendar


# ══════════════════════════════════════════════════════════════════════
#  CUSTOM DATE PICKER WIDGET
# ══════════════════════════════════════════════════════════════════════

class DatePickerPopup(ctk.CTkToplevel):
    """A calendar popup for picking a date visually."""

    def __init__(self, parent, callback):
        super().__init__(parent)

        self.callback = callback
        self.title("Pick a Date")
        self.geometry("320x360")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        # Start with the current month/year
        today = datetime.date.today()
        self.current_year = today.year
        self.current_month = today.month
        self.today = today

        # ── Navigation Header ─────────────────────────────────────────
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(padx=10, pady=(12, 4), fill="x")

        self.prev_btn = ctk.CTkButton(
            nav_frame, text="◀", width=40, height=32,
            font=ctk.CTkFont(size=16), command=self._prev_month,
        )
        self.prev_btn.pack(side="left")

        self.month_label = ctk.CTkLabel(
            nav_frame, text="", font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.month_label.pack(side="left", expand=True)

        self.next_btn = ctk.CTkButton(
            nav_frame, text="▶", width=40, height=32,
            font=ctk.CTkFont(size=16), command=self._next_month,
        )
        self.next_btn.pack(side="right")

        # ── Day-of-week Headers ───────────────────────────────────────
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(padx=10, pady=(6, 2), fill="x")

        for day_name in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]:
            lbl = ctk.CTkLabel(
                header_frame, text=day_name, width=38,
                font=ctk.CTkFont(size=11, weight="bold"), text_color="gray",
            )
            lbl.pack(side="left", expand=True)

        # ── Calendar Grid ─────────────────────────────────────────────
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(padx=10, pady=4, fill="both", expand=True)

        # ── Today Button ──────────────────────────────────────────────
        self.today_btn = ctk.CTkButton(
            self, text="Today", height=30, width=80,
            font=ctk.CTkFont(size=12),
            command=self._select_today,
        )
        self.today_btn.pack(pady=(2, 10))

        self._render_calendar()

    def _render_calendar(self):
        """Draw the calendar grid for the current month."""
        # Clear old buttons
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        self.month_label.configure(
            text=f"{calendar.month_name[self.current_month]}  {self.current_year}"
        )

        # Get the calendar matrix (weeks as rows)
        cal = calendar.monthcalendar(self.current_year, self.current_month)

        for week in cal:
            row_frame = ctk.CTkFrame(self.grid_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=1)

            for day in week:
                if day == 0:
                    # Empty cell for days outside the month
                    placeholder = ctk.CTkLabel(row_frame, text="", width=38)
                    placeholder.pack(side="left", expand=True)
                else:
                    is_today = (
                        day == self.today.day
                        and self.current_month == self.today.month
                        and self.current_year == self.today.year
                    )

                    btn = ctk.CTkButton(
                        row_frame,
                        text=str(day),
                        width=38,
                        height=32,
                        font=ctk.CTkFont(size=13, weight="bold" if is_today else "normal"),
                        fg_color="#3B8ED0" if is_today else "transparent",
                        hover_color="#1F6AA5",
                        text_color="#FFFFFF" if is_today else None,
                        corner_radius=6,
                        command=lambda d=day: self._pick_date(d),
                    )
                    btn.pack(side="left", expand=True, padx=1)

    def _prev_month(self):
        """Navigate to the previous month."""
        if self.current_month == 1:
            self.current_month = 12
            self.current_year -= 1
        else:
            self.current_month -= 1
        self._render_calendar()

    def _next_month(self):
        """Navigate to the next month."""
        if self.current_month == 12:
            self.current_month = 1
            self.current_year += 1
        else:
            self.current_month += 1
        self._render_calendar()

    def _pick_date(self, day):
        """A day was clicked — return the selected date."""
        selected = datetime.date(self.current_year, self.current_month, day)
        self.callback(selected)
        self.destroy()

    def _select_today(self):
        """Quick-select today's date."""
        self.callback(self.today)
        self.destroy()


# ══════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION
# ══════════════════════════════════════════════════════════════════════

class TaskManagerApp(ctk.CTk):
    """Main application window for the Task Manager."""

    def __init__(self):
        super().__init__()

        # ── Window Configuration ──────────────────────────────────────
        self.title("Task Manager")
        self.geometry("600x720")
        self.minsize(560, 660)
        self.resizable(True, True)

        # ── Data Storage ──────────────────────────────────────────────
        self.tasks = []
        self.completed_tasks = set()

        # ── Theme Setup ───────────────────────────────────────────────
        self.is_dark_mode = True
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ── Build the Interface ───────────────────────────────────────
        self._build_ui()

        # ── Show welcome status ───────────────────────────────────────
        self._show_status("Welcome! Add your first task above.", color="#3B8ED0")

    # ══════════════════════════════════════════════════════════════════
    #  UI CONSTRUCTION
    # ══════════════════════════════════════════════════════════════════

    def _build_ui(self):
        """Construct the single-screen interface."""

        # ── Title Header ──────────────────────────────────────────────
        self.header_label = ctk.CTkLabel(
            self, text="📋  Task Manager",
            font=ctk.CTkFont(size=24, weight="bold"),
        )
        self.header_label.pack(pady=(18, 4))

        today = datetime.date.today().strftime("%A, %B %d, %Y")
        self.date_label = ctk.CTkLabel(
            self, text=today,
            font=ctk.CTkFont(size=13), text_color="gray",
        )
        self.date_label.pack(pady=(0, 10))

        # ── Task Name Input ───────────────────────────────────────────
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.pack(padx=20, pady=(4, 4), fill="x")

        self.task_entry = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Enter a new task…",
            height=40, font=ctk.CTkFont(size=14),
        )
        self.task_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.task_entry.bind("<Return>", lambda event: self.add_task())

        self.add_button = ctk.CTkButton(
            self.input_frame, text="＋  Add", width=100, height=40,
            font=ctk.CTkFont(size=14, weight="bold"), command=self.add_task,
        )
        self.add_button.pack(side="right")

        # ── Deadline Input Row ────────────────────────────────────────
        self.deadline_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.deadline_frame.pack(padx=20, pady=(0, 6), fill="x")

        self.deadline_label = ctk.CTkLabel(
            self.deadline_frame, text="Deadline:",
            font=ctk.CTkFont(size=13),
        )
        self.deadline_label.pack(side="left", padx=(0, 6))

        # Date display entry (read-only, filled by date picker)
        self.date_entry = ctk.CTkEntry(
            self.deadline_frame, placeholder_text="Pick a date…",
            width=130, height=34, font=ctk.CTkFont(size=13),
            state="disabled",
        )
        self.date_entry.pack(side="left", padx=(0, 4))

        # Calendar picker button
        self.cal_button = ctk.CTkButton(
            self.deadline_frame, text="📅", width=36, height=34,
            font=ctk.CTkFont(size=16),
            command=self._open_date_picker,
        )
        self.cal_button.pack(side="left", padx=(0, 8))

        # Clear date button
        self.clear_date_btn = ctk.CTkButton(
            self.deadline_frame, text="✕", width=30, height=34,
            font=ctk.CTkFont(size=13),
            fg_color="#6c757d", hover_color="#565e64",
            command=self._clear_date,
        )
        self.clear_date_btn.pack(side="left", padx=(0, 10))

        # Time entry (HH:MM)
        self.time_entry = ctk.CTkEntry(
            self.deadline_frame, placeholder_text="HH:MM",
            width=75, height=34, font=ctk.CTkFont(size=13),
        )
        self.time_entry.pack(side="left", padx=(0, 6))

        # AM / PM selector
        self.ampm_var = ctk.StringVar(value="AM")
        self.ampm_menu = ctk.CTkOptionMenu(
            self.deadline_frame, variable=self.ampm_var,
            values=["AM", "PM"], width=65, height=34,
            font=ctk.CTkFont(size=13),
        )
        self.ampm_menu.pack(side="left", padx=(0, 6))

        # Hint label
        self.hint_label = ctk.CTkLabel(
            self.deadline_frame, text="(optional)",
            font=ctk.CTkFont(size=11), text_color="gray",
        )
        self.hint_label.pack(side="left")

        # Internal storage for selected date object
        self._selected_date = None

        # ── Task Count Label ──────────────────────────────────────────
        self.count_label = ctk.CTkLabel(
            self, text="Tasks: 0",
            font=ctk.CTkFont(size=12), text_color="gray",
        )
        self.count_label.pack(padx=24, anchor="w")

        # ── Task List Area ────────────────────────────────────────────
        self.list_frame = ctk.CTkScrollableFrame(
            self, label_text="Your Tasks",
            label_font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.list_frame.pack(padx=20, pady=(4, 6), fill="both", expand=True)

        self.empty_label = ctk.CTkLabel(
            self.list_frame,
            text="No tasks yet.\nType a task above and click Add.",
            font=ctk.CTkFont(size=13), text_color="gray",
        )
        self.empty_label.pack(pady=40)

        # ── Bottom Controls ───────────────────────────────────────────
        self.controls_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.controls_frame.pack(padx=20, pady=(6, 4), fill="x")

        self.delete_button = ctk.CTkButton(
            self.controls_frame, text="🗑  Delete Selected",
            width=160, height=38, font=ctk.CTkFont(size=13),
            fg_color="#D9534F", hover_color="#C9302C",
            command=self.delete_task,
        )
        self.delete_button.pack(side="left")

        self.clear_all_button = ctk.CTkButton(
            self.controls_frame, text="Clear All",
            width=100, height=38, font=ctk.CTkFont(size=13),
            fg_color="#6c757d", hover_color="#565e64",
            command=self.clear_all_tasks,
        )
        self.clear_all_button.pack(side="left", padx=(10, 0))

        self.theme_button = ctk.CTkButton(
            self.controls_frame, text="☀  Light Mode",
            width=140, height=38, font=ctk.CTkFont(size=13),
            fg_color="#6c757d", hover_color="#565e64",
            command=self.toggle_dark_mode,
        )
        self.theme_button.pack(side="right")

        # ── Status Bar ────────────────────────────────────────────────
        self.status_label = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12), height=28,
        )
        self.status_label.pack(padx=20, pady=(2, 10), fill="x")

    # ══════════════════════════════════════════════════════════════════
    #  DATE PICKER
    # ══════════════════════════════════════════════════════════════════

    def _open_date_picker(self):
        """Open the calendar popup to pick a date."""
        DatePickerPopup(self, self._on_date_selected)

    def _on_date_selected(self, selected_date):
        """Callback when a date is picked from the calendar."""
        self._selected_date = selected_date
        # Update the date entry field
        self.date_entry.configure(state="normal")
        self.date_entry.delete(0, "end")
        self.date_entry.insert(0, selected_date.strftime("%d/%m/%Y"))
        self.date_entry.configure(state="disabled")

    def _clear_date(self):
        """Clear the selected date."""
        self._selected_date = None
        self.date_entry.configure(state="normal")
        self.date_entry.delete(0, "end")
        self.date_entry.configure(state="disabled")

    # ══════════════════════════════════════════════════════════════════
    #  DEADLINE VALIDATION
    # ══════════════════════════════════════════════════════════════════

    def _parse_deadline(self):
        """
        Parse and validate the deadline fields.
        Returns a formatted deadline string, None if empty, or False if invalid.
        """
        time_text = self.time_entry.get().strip()
        has_date = self._selected_date is not None

        # Both empty = no deadline
        if not has_date and not time_text:
            return None

        # Time without date
        if time_text and not has_date:
            return False

        # Date only
        if has_date and not time_text:
            return self._selected_date.strftime("%d %b %Y")

        # Both date and time — validate time
        try:
            time_parts = time_text.split(":")
            hour = int(time_parts[0])
            minute = int(time_parts[1]) if len(time_parts) > 1 else 0

            if hour < 1 or hour > 12 or minute < 0 or minute > 59:
                return False

            ampm = self.ampm_var.get()
            return self._selected_date.strftime("%d %b %Y") + f"  {hour:02d}:{minute:02d} {ampm}"
        except (ValueError, IndexError):
            return False

    def _clear_deadline_fields(self):
        """Clear all deadline input fields."""
        self._clear_date()
        self.time_entry.delete(0, "end")
        self.ampm_var.set("AM")

    # ══════════════════════════════════════════════════════════════════
    #  TASK OPERATIONS
    # ══════════════════════════════════════════════════════════════════

    def add_task(self):
        """Add a new task to the list."""
        task_text = self.task_entry.get().strip()

        if not task_text:
            self._show_toast(
                "⚠  Cannot Add Empty Task!\nPlease type a task before clicking Add.",
                bg_color="#E65100", duration_ms=3000,
            )
            self._show_status("⚠  Cannot add an empty task.", color="#D9534F")
            self.task_entry.focus()
            return

        existing_names = [t["name"].lower() for t in self.tasks]
        if task_text.lower() in existing_names:
            self._show_toast(
                f"⚠  Duplicate Task!\n\"{task_text}\" already exists in your list.",
                bg_color="#E65100", duration_ms=3000,
            )
            self._show_status("⚠  This task already exists.", color="#D9534F")
            self.task_entry.focus()
            return

        deadline = self._parse_deadline()
        if deadline is False:
            self._show_toast(
                "⚠  Invalid Deadline!\nPick a date first, then enter time as HH:MM.",
                bg_color="#E65100", duration_ms=3000,
            )
            self._show_status("⚠  Invalid deadline format.", color="#D9534F")
            return

        self.tasks.append({"name": task_text, "deadline": deadline})
        self.task_entry.delete(0, "end")
        self._clear_deadline_fields()
        self._refresh_task_list()

        if deadline:
            self._show_status(
                f"✓  Task added: \"{task_text}\" — Due: {deadline}", color="#5CB85C"
            )
        else:
            self._show_status(f"✓  Task added: \"{task_text}\"", color="#5CB85C")
        self.task_entry.focus()

    def delete_task(self):
        """Delete the currently selected (checked) task with confirmation."""
        selected = self._get_selected_indices()

        if not selected:
            self._show_toast(
                "⚠  No Task Selected!\nPlease tick a checkbox to select a task first.",
                bg_color="#E65100", duration_ms=3000,
            )
            self._show_status("⚠  Please select a task to delete.", color="#D9534F")
            return

        removed_names = [self.tasks[idx]["name"] for idx in selected]
        if len(removed_names) == 1:
            confirm_msg = f"Are you sure you want to delete the task:\n\"{removed_names[0]}\"?"
        else:
            task_list = "\n".join(f"• {name}" for name in removed_names)
            confirm_msg = f"Are you sure you want to delete these {len(removed_names)} tasks?\n\n{task_list}"

        confirm = messagebox.askyesno("Confirm Delete", confirm_msg)
        if not confirm:
            self._show_status("ℹ  Deletion cancelled.", color="#3B8ED0")
            return

        for idx in sorted(selected, reverse=True):
            self.completed_tasks.discard(self.tasks[idx]["name"])
            del self.tasks[idx]

        self._refresh_task_list()

        if len(removed_names) == 1:
            self._show_toast(
                f"🗑  Task Deleted!\n\"{removed_names[0]}\" has been removed.",
                bg_color="#C62828", duration_ms=3000,
            )
            self._show_status(f"✓  Deleted: \"{removed_names[0]}\"", color="#5CB85C")
        else:
            self._show_toast(
                f"🗑  {len(removed_names)} Tasks Deleted!\nAll selected tasks have been removed.",
                bg_color="#C62828", duration_ms=3000,
            )
            self._show_status(f"✓  Deleted {len(removed_names)} tasks.", color="#5CB85C")

    def clear_all_tasks(self):
        """Remove every task after confirmation."""
        if not self.tasks:
            self._show_status("ℹ  No tasks to clear.", color="#3B8ED0")
            return

        confirm = messagebox.askyesno(
            "Confirm Clear All",
            f"Are you sure you want to delete all {len(self.tasks)} task(s)?",
        )
        if confirm:
            count = len(self.tasks)
            self.tasks.clear()
            self.completed_tasks.clear()
            self._refresh_task_list()
            self._show_toast(
                f"🗑  All {count} Task(s) Cleared!\nYour task list is now empty.",
                bg_color="#C62828", duration_ms=3000,
            )
            self._show_status("✓  All tasks cleared.", color="#5CB85C")

    # ══════════════════════════════════════════════════════════════════
    #  DARK MODE TOGGLE
    # ══════════════════════════════════════════════════════════════════

    def toggle_dark_mode(self):
        """Switch between Light and Dark appearance modes."""
        if self.is_dark_mode:
            ctk.set_appearance_mode("light")
            self.theme_button.configure(text="🌙  Dark Mode")
            self._show_status("☀  Switched to Light Mode.", color="#3B8ED0")
        else:
            ctk.set_appearance_mode("dark")
            self.theme_button.configure(text="☀  Light Mode")
            self._show_status("🌙  Switched to Dark Mode.", color="#3B8ED0")
        self.is_dark_mode = not self.is_dark_mode

    # ══════════════════════════════════════════════════════════════════
    #  INTERNAL HELPERS
    # ══════════════════════════════════════════════════════════════════

    def _refresh_task_list(self):
        """Re-render the task list from the data store."""
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        self.count_label.configure(text=f"Tasks: {len(self.tasks)}")

        if not self.tasks:
            self.empty_label = ctk.CTkLabel(
                self.list_frame,
                text="No tasks yet.\nType a task above and click Add.",
                font=ctk.CTkFont(size=13), text_color="gray",
            )
            self.empty_label.pack(pady=40)
            return

        self.check_vars = []

        for idx, task_data in enumerate(self.tasks):
            task_name = task_data["name"]
            deadline = task_data["deadline"]

            row = ctk.CTkFrame(self.list_frame, corner_radius=8)
            row.pack(fill="x", padx=4, pady=3)

            left_frame = ctk.CTkFrame(row, fg_color="transparent")
            left_frame.pack(side="left", fill="x", expand=True, padx=10, pady=6)

            is_completed = task_name in self.completed_tasks
            var = ctk.StringVar(value="on" if is_completed else "off")
            self.check_vars.append(var)

            checkbox = ctk.CTkCheckBox(
                left_frame, text=task_name, variable=var,
                onvalue="on", offvalue="off",
                font=ctk.CTkFont(size=14), corner_radius=6,
                command=lambda v=var, t=task_name: self._on_task_checked(v, t),
            )
            checkbox.pack(anchor="w")

            if deadline:
                deadline_label = ctk.CTkLabel(
                    left_frame,
                    text=f"📅  Due: {deadline}",
                    font=ctk.CTkFont(size=11), text_color="#F0AD4E",
                )
                deadline_label.pack(anchor="w", padx=(28, 0))

            num_label = ctk.CTkLabel(
                row, text=f"#{idx + 1}",
                font=ctk.CTkFont(size=11), text_color="gray", width=30,
            )
            num_label.pack(side="right", padx=(0, 12))

    def _get_selected_indices(self):
        """Return list of indices for checked tasks."""
        selected = []
        if hasattr(self, "check_vars"):
            for idx, var in enumerate(self.check_vars):
                if var.get() == "on":
                    selected.append(idx)
        return selected

    def _on_task_checked(self, var, task_text):
        """Show a toast notification when a task is marked as completed."""
        if var.get() == "on":
            self.completed_tasks.add(task_text)
            self._show_toast(
                f"✅  Task Completed!\n\"{task_text}\" has been successfully completed.",
                bg_color="#2E7D32", duration_ms=3000,
            )
            self._show_status(f"✓  Completed: \"{task_text}\"", color="#5CB85C")
        else:
            self.completed_tasks.discard(task_text)

    # ══════════════════════════════════════════════════════════════════
    #  TOAST NOTIFICATION (auto-dismissing overlay)
    # ══════════════════════════════════════════════════════════════════

    def _show_toast(self, message, bg_color="#2E7D32", duration_ms=3000):
        """Display a large, conspicuous toast banner that auto-disappears."""
        if hasattr(self, "_toast_frame") and self._toast_frame is not None:
            try:
                self._toast_frame.destroy()
            except Exception:
                pass

        self._toast_frame = ctk.CTkFrame(
            self, fg_color=bg_color, corner_radius=12, border_width=0,
        )

        toast_label = ctk.CTkLabel(
            self._toast_frame, text=message,
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FFFFFF", wraplength=400, justify="center",
        )
        toast_label.pack(padx=24, pady=16)

        dismiss_btn = ctk.CTkButton(
            self._toast_frame, text="OK", width=70, height=28,
            font=ctk.CTkFont(size=12),
            fg_color="#FFFFFF", text_color=bg_color,
            hover_color="#E0E0E0", corner_radius=6,
            command=self._dismiss_toast,
        )
        dismiss_btn.pack(pady=(0, 12))

        self._toast_frame.place(relx=0.5, rely=0.45, anchor="center")
        self._toast_frame.lift()
        self._toast_after_id = self.after(duration_ms, self._dismiss_toast)

    def _dismiss_toast(self):
        """Remove the toast overlay."""
        if hasattr(self, "_toast_after_id") and self._toast_after_id is not None:
            try:
                self.after_cancel(self._toast_after_id)
            except Exception:
                pass
            self._toast_after_id = None

        if hasattr(self, "_toast_frame") and self._toast_frame is not None:
            try:
                self._toast_frame.destroy()
            except Exception:
                pass
            self._toast_frame = None

    def _show_status(self, message, color="#FFFFFF"):
        """Display a status message with colour feedback."""
        self.status_label.configure(text=message, text_color=color)


# ══════════════════════════════════════════════════════════════════════
#  ENTRY POINT
# ══════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = TaskManagerApp()
    app.mainloop()
