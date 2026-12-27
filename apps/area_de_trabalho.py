#!/usr/bin/env python3
import os
import subprocess
import sys
import time
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)

APPS = [
    ("Calculadora", "calculadora.py", "fx"),
    ("Calendário", "calendario.py", "31"),
    ("Relógio", "relogio.py", "◷"),
    ("Bloco de Notas", "bloco_de_notas.py", "Aa"),
    ("Gerenciador", "gerenciador.py", "▤"),
    ("Monitor", "monitor.py", "▦"),
    ("Terminal", os.path.join(ROOT_DIR, "mini_os_gui.py"), ">_"),
]

LOCK_PASSWORD = "1234"

WALLPAPERS = [
    ("Oceano", "#0b1d33", "#3a6ea5"),
    ("Floresta", "#0f2e1d", "#2f7d4f"),
    ("Pôr do sol", "#2b1055", "#ff7e5f"),
    ("Grafite", "#1c1c1c", "#4a4a4a"),
    ("Lavanda", "#2a1b3d", "#8e6bbf"),
]


def lerp_color(a, b, t):
    def channel(x, y):
        return int(int(x, 16) + (int(y, 16) - int(x, 16)) * t)

    return f"#{channel(a[1:3], b[1:3]):02x}{channel(a[3:5], b[3:5]):02x}{channel(a[5:7], b[5:7]):02x}"


class Desktop(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("mini-OS - Área de Trabalho")
        self.geometry("1280x800")
        try:
            self.state("zoomed")
        except tk.TclError:
            pass

        self.app_procs = {label: [] for label, _script, _symbol in APPS}
        self.dock_buttons = {}
        self.icon_widgets = {}
        self.colors = (WALLPAPERS[0][1], WALLPAPERS[0][2])
        self.last_activity = time.time()
        self.idle_lock_seconds = 180

        self._build_topbar()
        self._build_dock()
        self._build_wallpaper()
        self._build_icons()
        self._build_menu()
        self._build_lock_screen()

        self.bind("<Configure>", self._on_resize)
        self.bind("<Control-l>", lambda _event: self.lock())
        self.bind("<Key>", self._poke)
        self.bind("<Button>", self._poke)
        self.after(1000, self._reap)
        self.after(1000, self._tick)
        self.after(1000, self._lock_tick)

    def _build_topbar(self):
        bar = tk.Frame(self, bg="#0f0f0f", height=36)
        bar.pack(side=tk.TOP, fill=tk.X)
        bar.pack_propagate(False)

        tk.Label(bar, text="mini-OS", bg="#0f0f0f", fg="#7ee787", font=("DejaVu Sans", 12, "bold")).pack(
            side=tk.LEFT, padx=12
        )

        self.menu_button = tk.Menubutton(
            bar,
            text="Atividades",
            bg="#0f0f0f",
            fg="#e6e6e6",
            activebackground="#2a2a2a",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            padx=10,
        )
        self.menu_button.pack(side=tk.LEFT)

        self.clock_label = tk.Label(bar, bg="#0f0f0f", fg="#e6e6e6", font=("DejaVu Sans", 11))
        self.clock_label.pack(side=tk.RIGHT, padx=14)

    def _build_dock(self):
        dock = tk.Frame(self, bg="#141414", height=78)
        dock.pack(side=tk.BOTTOM, fill=tk.X)
        dock.pack_propagate(False)

        bar = tk.Frame(dock, bg="#141414")
        bar.place(relx=0.5, rely=0.5, anchor="center")

        for label, script, _symbol in APPS:
            btn = tk.Button(
                bar,
                text=label,
                command=lambda l=label, s=script: self.launch(l, s),
                bg="#2d2d2d",
                fg="#e6e6e6",
                activebackground="#3d3d3d",
                activeforeground="#ffffff",
                relief=tk.FLAT,
                font=("DejaVu Sans", 10),
                padx=12,
                pady=8,
            )
            btn.pack(side=tk.LEFT, padx=5)
            self.app_procs.setdefault(label, [])
            self.dock_buttons[label] = btn

    def _build_wallpaper(self):
        self.wallpaper = tk.Canvas(self, bg="#111111", highlightthickness=0)
        self.wallpaper.pack(fill=tk.BOTH, expand=True)
        self.wallpaper.bind("<Configure>", lambda _event: self._on_resize())

    def _build_icons(self):
        for label, script, symbol in APPS:
            rect = self.wallpaper.create_rectangle(0, 0, 0, 0, fill="#2a2a2a", outline="#3a3a3a", width=1)
            icon_text = self.wallpaper.create_text(0, 0, text=symbol, fill="#7ee787", font=("DejaVu Sans", 22, "bold"))
            name_text = self.wallpaper.create_text(0, 0, text=label, fill="#eeeeee", font=("DejaVu Sans", 10))
            items = (rect, icon_text, name_text)
            self.icon_widgets[label] = items
            for item in items:
                self.wallpaper.tag_bind(item, "<Button-1>", lambda _e, l=label, s=script: self.launch(l, s))
        self._layout_icons()

    def _layout_icons(self):
        width = self.wallpaper.winfo_width() or 1280
        columns = max(1, width // 120)
        for index, (label, _script, _symbol) in enumerate(APPS):
            col = index % columns
            row = index // columns
            x = 28 + col * 118
            y = 28 + row * 126
            rect, icon_text, name_text = self.icon_widgets[label]
            self.wallpaper.coords(rect, x, y, x + 88, y + 88)
            self.wallpaper.coords(icon_text, x + 44, y + 38)
            self.wallpaper.coords(name_text, x + 44, y + 104)

    def _draw_background(self):
        if not self.wallpaper.winfo_exists():
            return
        width = self.wallpaper.winfo_width() or 1280
        height = self.wallpaper.winfo_height() or 800
        self.wallpaper.delete("bg")
        top, bottom = self.colors
        steps = 56
        for i in range(steps):
            y0 = int(height * i / steps)
            y1 = int(height * (i + 1) / steps)
            color = lerp_color(top, bottom, i / max(1, steps - 1))
            self.wallpaper.create_rectangle(0, y0, width, y1, fill=color, outline="", tags="bg")

    def _on_resize(self, _event=None):
        if not self.wallpaper.winfo_exists():
            return
        self._draw_background()
        self._layout_icons()

    def _build_menu(self):
        self.desktop_menu = tk.Menu(self, tearoff=0)
        wallpaper_menu = tk.Menu(self.desktop_menu, tearoff=0)
        for name, top, bottom in WALLPAPERS:
            wallpaper_menu.add_command(
                label=name,
                command=lambda t=top, b=bottom: self.set_wallpaper(t, b),
            )
        self.desktop_menu.add_cascade(label="Papel de parede", menu=wallpaper_menu)
        self.desktop_menu.add_separator()
        self.desktop_menu.add_command(label="Sobre o mini-OS", command=self.show_about)
        self.desktop_menu.add_command(label="Bloquear", command=self.lock)
        self.desktop_menu.add_separator()
        self.desktop_menu.add_command(label="Sair", command=self.destroy)
        self.wallpaper.bind("<Button-3>", self.show_desktop_menu)

        activities_menu = tk.Menu(self.menu_button, tearoff=0)
        for label, script, _symbol in APPS:
            activities_menu.add_command(
                label=label,
                command=lambda l=label, s=script: self.launch(l, s),
            )
        activities_menu.add_separator()
        activities_menu.add_command(label="Bloquear", command=self.lock)
        activities_menu.add_command(label="Sair", command=self.destroy)
        self.menu_button.config(menu=activities_menu)

    def show_desktop_menu(self, event):
        self.desktop_menu.tk_popup(event.x_root, event.y_root)

    def set_wallpaper(self, top, bottom):
        self.colors = (top, bottom)
        self._draw_background()

    def show_about(self):
        tk.messagebox.showinfo(
            "Sobre",
            "mini-OS desktop\nKernel simulado + apps em Tkinter",
        )

    def _build_lock_screen(self):
        self.locked = False
        self.lock_screen = tk.Frame(self, bg="#0b0f14")
        inner = tk.Frame(self.lock_screen, bg="#0b0f14")
        inner.place(relx=0.5, rely=0.45, anchor="center")

        tk.Label(inner, text="mini-OS", bg="#0b0f14", fg="#7ee787", font=("DejaVu Sans", 18, "bold")).pack()
        self.lock_time = tk.Label(inner, text="--:--", bg="#0b0f14", fg="#ffffff", font=("DejaVu Sans Mono", 64, "bold"))
        self.lock_time.pack(pady=(8, 0))
        self.lock_date = tk.Label(inner, text="", bg="#0b0f14", fg="#bbbbbb", font=("DejaVu Sans", 16))
        self.lock_date.pack()

        tk.Label(inner, text="Senha", bg="#0b0f14", fg="#e6e6e6", font=("DejaVu Sans", 12)).pack(pady=(26, 4))
        self.lock_entry = tk.Entry(
            inner,
            show="*",
            width=18,
            justify="center",
            font=("DejaVu Sans Mono", 16),
            bg="#1c1c1c",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief=tk.FLAT,
        )
        self.lock_entry.pack(ipady=6)
        self.lock_entry.bind("<Return>", lambda _event: self._try_unlock())

        self.lock_error = tk.Label(inner, text="", bg="#0b0f14", fg="#ff8a8a", font=("DejaVu Sans", 10))
        self.lock_error.pack(pady=(4, 0))

        tk.Button(
            inner,
            text="Desbloquear",
            command=self._try_unlock,
            bg="#256d46",
            fg="#ffffff",
            activebackground="#2f8a58",
            relief=tk.FLAT,
            font=("DejaVu Sans", 12, "bold"),
            padx=18,
            pady=8,
        ).pack(pady=(14, 4))

        tk.Label(inner, text="senha de teste: 1234", bg="#0b0f14", fg="#666666", font=("DejaVu Sans", 10)).pack()
        self.lock_screen.place_forget()

    def lock(self):
        self.locked = True
        self.lock_entry.delete(0, tk.END)
        self.lock_error.config(text="")
        self.lock_screen.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.lock_screen.tkraise()
        self.lock_entry.focus_set()
        self._update_lock_clock()

    def unlock(self):
        self.locked = False
        self.lock_screen.place_forget()

    def _try_unlock(self):
        if self.lock_entry.get() == LOCK_PASSWORD:
            self.unlock()
            return

        self.lock_entry.delete(0, tk.END)
        self.lock_error.config(text="senha incorreta")
        self.lock_entry.config(bg="#401515")
        self.after(350, lambda: self.lock_entry.config(bg="#1c1c1c"))

    def _update_lock_clock(self):
        self.lock_time.config(text=time.strftime("%H:%M"))
        self.lock_date.config(text=time.strftime("%A, %d de %B de %Y"))

    def _lock_tick(self):
        if self.locked:
            self._update_lock_clock()
        self.after(1000, self._lock_tick)

    def _poke(self, _event=None):
        self.last_activity = time.time()

    def _check_idle_lock(self):
        if not self.locked and time.time() - self.last_activity > self.idle_lock_seconds:
            self.lock()

    def launch(self, label, script):
        path = script if os.path.isabs(script) else os.path.join(BASE_DIR, script)
        if not os.path.exists(path):
            return
        proc = subprocess.Popen([sys.executable, path], cwd=BASE_DIR)
        self.app_procs.setdefault(label, []).append(proc)
        self._update_dock()

    def _reap(self):
        self._update_dock()
        self.after(1000, self._reap)

    def _update_dock(self):
        for label, procs in self.app_procs.items():
            running = any(proc.poll() is None for proc in procs)
            procs[:] = [proc for proc in procs if proc.poll() is None]
            btn = self.dock_buttons.get(label)
            if btn is not None:
                btn.config(bg="#256d46" if running else "#2d2d2d")

    def _tick(self):
        self._check_idle_lock()
        now = time.strftime("%H:%M")
        today = time.strftime("%d/%m/%Y")
        self.clock_label.config(text=f"{now}  •  {today}")
        self.after(1000, self._tick)


if __name__ == "__main__":
    Desktop().mainloop()
