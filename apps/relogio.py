#!/usr/bin/env python3
import datetime
import tkinter as tk

DAYS_PT = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
MONTHS_PT = ["", "janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


class ClockApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Relógio")
        self.geometry("430x230")
        self.configure(bg="#111111")

        self.time_label = tk.Label(
            self,
            bg="#111111",
            fg="#7ee787",
            font=("DejaVu Sans Mono", 44, "bold"),
        )
        self.time_label.pack(pady=(28, 4))

        self.date_label = tk.Label(
            self,
            bg="#111111",
            fg="#bbbbbb",
            font=("DejaVu Sans", 14),
        )
        self.date_label.pack()

        self.update_clock()

    def update_clock(self):
        now = datetime.datetime.now()
        self.time_label.config(text=now.strftime("%H:%M:%S"))
        weekday = DAYS_PT[now.weekday()]
        self.date_label.config(text=f"{weekday}, {now.day} de {MONTHS_PT[now.month]} de {now.year}")
        self.after(250, self.update_clock)


if __name__ == "__main__":
    ClockApp().mainloop()
