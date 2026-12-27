#!/usr/bin/env python3
import os
import subprocess
import sys
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

APPS = [
    ("Calculadora", "calculadora.py"),
    ("Calendário", "calendario.py"),
    ("Relógio", "relogio.py"),
    ("Bloco de Notas", "bloco_de_notas.py"),
    ("Gerenciador de Arquivos", "gerenciador.py"),
    ("Monitor do Sistema", "monitor.py"),
    ("Terminal mini-OS", os.path.join(ROOT_DIR, "mini_os_gui.py")),
]


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("mini-OS - Aplicativos")
        self.geometry("520x430")
        self.configure(bg="#1e1e1e")
        self.processes = []
        self.after(1000, self._reap)

        tk.Label(
            self,
            text="Aplicativos",
            bg="#1e1e1e",
            fg="#7ee787",
            font=("DejaVu Sans", 22, "bold"),
        ).pack(pady=(24, 18))

        grid = tk.Frame(self, bg="#1e1e1e")
        grid.pack(fill=tk.BOTH, expand=True, padx=24, pady=10)

        for index, (label, script) in enumerate(APPS):
            row = index // 2
            col = index % 2
            tk.Button(
                grid,
                text=label,
                command=lambda s=script: self.launch(s),
                bg="#2d2d2d",
                fg="#e6e6e6",
                activebackground="#3d3d3d",
                activeforeground="#ffffff",
                relief=tk.FLAT,
                font=("DejaVu Sans", 12),
                height=2,
            ).grid(row=row, column=col, sticky="nsew", padx=8, pady=8)

        for r in range(3):
            grid.rowconfigure(r, weight=1)
        for c in range(2):
            grid.columnconfigure(c, weight=1)

    def _reap(self):
        self.processes = [proc for proc in self.processes if proc.poll() is None]
        self.after(1000, self._reap)

    def launch(self, script):
        path = script if os.path.isabs(script) else os.path.join(BASE_DIR, script)
        if not os.path.exists(path):
            return
        proc = subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        self.processes.append(proc)


if __name__ == "__main__":
    Launcher().mainloop()
