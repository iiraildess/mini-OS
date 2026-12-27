#!/usr/bin/env python3
import calendar
import datetime
import tkinter as tk

WEEKDAYS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
MONTH_NAMES = [calendar.month_name[m].capitalize() for m in range(13)]


class CalendarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calendário")
        self.geometry("430x430")
        self.configure(bg="#f5f5f5")

        today = datetime.date.today()
        self.year = today.year
        self.month = today.month

        top = tk.Frame(self, bg="#f5f5f5")
        top.pack(fill=tk.X, padx=10, pady=(10, 6))

        tk.Button(top, text="<", command=self.prev_month, width=3).pack(side=tk.LEFT)
        self.title_label = tk.Label(top, bg="#f5f5f5", font=("DejaVu Sans", 16, "bold"))
        self.title_label.pack(side=tk.LEFT, expand=True)
        tk.Button(top, text=">", command=self.next_month, width=3).pack(side=tk.RIGHT)
        tk.Button(top, text="Hoje", command=self.go_today).pack(side=tk.RIGHT, padx=(0, 6))

        self.grid_frame = tk.Frame(self, bg="#f5f5f5")
        self.grid_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.render()

    def prev_month(self):
        self.month -= 1
        if self.month == 0:
            self.month = 12
            self.year -= 1
        self.render()

    def next_month(self):
        self.month += 1
        if self.month == 13:
            self.month = 1
            self.year += 1
        self.render()

    def go_today(self):
        today = datetime.date.today()
        self.year = today.year
        self.month = today.month
        self.render()

    def render(self):
        self.title_label.config(text=f"{MONTH_NAMES[self.month]} {self.year}")

        for child in self.grid_frame.winfo_children():
            child.destroy()

        for col, name in enumerate(WEEKDAYS):
            tk.Label(
                self.grid_frame,
                text=name,
                bg="#e0e0e0",
                width=6,
                font=("DejaVu Sans", 10, "bold"),
            ).grid(row=0, column=col, sticky="nsew", padx=1, pady=1)

        today = datetime.date.today()
        weeks = calendar.monthcalendar(self.year, self.month)

        for row, week in enumerate(weeks, start=1):
            for col, day in enumerate(week):
                if day == 0:
                    bg = "#f5f5f5"
                    fg = "#bbbbbb"
                    text = ""
                else:
                    bg = "#ffffff"
                    fg = "#222222"
                    text = str(day)
                    if self.year == today.year and self.month == today.month and day == today.day:
                        bg = "#2e7d32"
                        fg = "#ffffff"
                    elif col == 6:
                        fg = "#c62828"

                tk.Label(
                    self.grid_frame,
                    text=text,
                    bg=bg,
                    fg=fg,
                    width=6,
                    height=2,
                    relief=tk.RIDGE,
                    font=("DejaVu Sans", 11),
                ).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)

        for c in range(7):
            self.grid_frame.columnconfigure(c, weight=1)
        for r in range(len(weeks) + 1):
            self.grid_frame.rowconfigure(r, weight=1)


if __name__ == "__main__":
    CalendarApp().mainloop()
