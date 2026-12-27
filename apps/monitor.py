#!/usr/bin/env python3
import os
import time
import tkinter as tk
from tkinter import ttk


def cpu_times():
    with open("/proc/stat", "r", encoding="utf-8") as fh:
        line = fh.readline()
    parts = line.split()
    values = [int(x) for x in parts[1:]]
    idle = values[3] + (values[4] if len(values) > 4 else 0)
    total = sum(values)
    return idle, total


def memory_info():
    info = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as fh:
        for line in fh:
            key, value = line.split(":", 1)
            info[key.strip()] = int(value.strip().split()[0])
    total = info.get("MemTotal", 0)
    available = info.get("MemAvailable", info.get("MemFree", 0))
    used = max(0, total - available)
    return used, total


def disk_info():
    stat = os.statvfs("/")
    total = stat.f_blocks * stat.f_frsize
    free = stat.f_bavail * stat.f_frsize
    used = max(0, total - free)
    return used, total


def uptime_seconds():
    with open("/proc/uptime", "r", encoding="utf-8") as fh:
        return float(fh.read().split()[0])


def process_count():
    count = 0
    with os.scandir("/proc") as entries:
        for entry in entries:
            if entry.name.isdigit():
                count += 1
    return count


def format_uptime(seconds):
    seconds = int(seconds)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes, secs = divmod(seconds, 60)
    if days:
        return f"{days}d {hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def format_bytes(value):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{value} B"


class Monitor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Monitor do Sistema")
        self.geometry("520x520")
        self.configure(bg="#141414")

        self.prev_cpu = None

        tk.Label(
            self,
            text="Monitor do Sistema",
            bg="#141414",
            fg="#7ee787",
            font=("DejaVu Sans", 18, "bold"),
        ).pack(pady=(18, 10))

        self.widgets = {}
        for name in ("CPU", "Memória", "Disco"):
            frame = tk.Frame(self, bg="#141414")
            frame.pack(fill=tk.X, padx=24, pady=8)

            tk.Label(frame, text=name, bg="#141414", fg="#e6e6e6", font=("DejaVu Sans", 11)).pack(anchor=tk.W)
            bar = ttk.Progressbar(frame, length=440, mode="determinate")
            bar.pack(fill=tk.X, pady=(4, 2))
            value = tk.Label(frame, text="--", bg="#141414", fg="#bbbbbb", font=("DejaVu Sans Mono", 10), anchor=tk.W)
            value.pack(fill=tk.X)
            self.widgets[name] = (bar, value)

        info = tk.Frame(self, bg="#141414")
        info.pack(fill=tk.X, padx=24, pady=(16, 8))
        self.info_labels = {}
        for key, label in (("uptime", "Uptime"), ("load", "Carga"), ("procs", "Processos")):
            row = tk.Frame(info, bg="#141414")
            row.pack(fill=tk.X, pady=3)
            tk.Label(row, text=label, bg="#141414", fg="#e6e6e6", width=12, anchor=tk.W).pack(side=tk.LEFT)
            value = tk.Label(row, text="--", bg="#141414", fg="#bbbbbb", font=("DejaVu Sans Mono", 10), anchor=tk.W)
            value.pack(side=tk.LEFT)
            self.info_labels[key] = value

        self.update_stats()

    def update_stats(self):
        idle, total = cpu_times()
        if self.prev_cpu is None:
            cpu_percent = 0.0
        else:
            prev_idle, prev_total = self.prev_cpu
            delta_total = total - prev_total
            delta_idle = idle - prev_idle
            cpu_percent = 100.0 * (1.0 - delta_idle / delta_total) if delta_total > 0 else 0.0
        self.prev_cpu = (idle, total)
        cpu_percent = max(0.0, min(100.0, cpu_percent))

        mem_used, mem_total = memory_info()
        mem_percent = 100.0 * mem_used / mem_total if mem_total else 0.0

        disk_used, disk_total = disk_info()
        disk_percent = 100.0 * disk_used / disk_total if disk_total else 0.0

        bars = {
            "CPU": (cpu_percent, f"{cpu_percent:.1f}%"),
            "Memória": (mem_percent, f"{mem_percent:.1f}%  ({format_bytes(mem_used)} / {format_bytes(mem_total)})"),
            "Disco": (disk_percent, f"{disk_percent:.1f}%  ({format_bytes(disk_used)} / {format_bytes(disk_total)})"),
        }
        for name, (percent, text) in bars.items():
            bar, value = self.widgets[name]
            bar["value"] = percent
            value.config(text=text)

        try:
            load = os.getloadavg()
            load_text = " ".join(f"{x:.2f}" for x in load)
        except OSError:
            load_text = "--"

        self.info_labels["uptime"].config(text=format_uptime(uptime_seconds()))
        self.info_labels["load"].config(text=load_text)
        self.info_labels["procs"].config(text=str(process_count()))

        self.after(1000, self.update_stats)


if __name__ == "__main__":
    Monitor().mainloop()
