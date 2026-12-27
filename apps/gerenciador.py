#!/usr/bin/env python3
import datetime
import os
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk


def human_size(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(value)} {unit}"
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


class FileManager(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gerenciador de Arquivos")
        self.geometry("980x620")

        self.path = os.path.expanduser("~")
        self.paths = {}

        top = tk.Frame(self)
        top.pack(fill=tk.X, padx=8, pady=8)

        tk.Button(top, text="Início", command=self.go_home).pack(side=tk.LEFT)
        tk.Button(top, text="Subir", command=self.go_up).pack(side=tk.LEFT, padx=(6, 0))
        tk.Button(top, text="Atualizar", command=self.refresh).pack(side=tk.LEFT, padx=(6, 0))

        self.path_var = tk.StringVar(value=self.path)
        path_entry = tk.Entry(top, textvariable=self.path_var, font=("DejaVu Sans Mono", 10))
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0), ipady=4)
        path_entry.bind("<Return>", lambda _event: self.navigate(self.path_var.get()))

        frame = ttk.Frame(self)
        frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        self.tree = ttk.Treeview(frame, columns=("size", "modified"), show="tree headings")
        self.tree.heading("#0", text="Nome")
        self.tree.heading("size", text="Tamanho")
        self.tree.heading("modified", text="Modificado")
        self.tree.column("#0", width=420, anchor=tk.W)
        self.tree.column("size", width=120, anchor=tk.E)
        self.tree.column("modified", width=180, anchor=tk.W)

        scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

        self.tree.bind("<Double-1>", self.on_double_click)
        self.tree.tag_configure("dir", foreground="#1a56db")
        self.tree.tag_configure("file", foreground="#111111")

        self.refresh()

    def navigate(self, path):
        path = os.path.abspath(os.path.expanduser(path.strip()))
        if os.path.isdir(path):
            self.path = path
            self.path_var.set(path)
            self.refresh()
        else:
            messagebox.showerror("Erro", "Pasta não encontrada.")

    def go_up(self):
        self.navigate(os.path.dirname(self.path))

    def go_home(self):
        self.navigate(os.path.expanduser("~"))

    def refresh(self):
        self.paths.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            entries = list(os.scandir(self.path))
        except OSError as exc:
            messagebox.showerror("Erro", f"Não foi possível ler a pasta:\n{exc}")
            return

        entries.sort(key=lambda e: (not e.is_dir(follow_symlinks=False), e.name.lower()))

        for entry in entries:
            full = entry.path
            is_dir = entry.is_dir(follow_symlinks=False)
            try:
                stat = entry.stat(follow_symlinks=False)
                size = "" if is_dir else human_size(stat.st_size)
                modified = datetime.datetime.fromtimestamp(stat.st_mtime).strftime("%d/%m/%Y %H:%M")
            except OSError:
                size = ""
                modified = ""

            iid = self.tree.insert(
                "",
                "end",
                text=entry.name,
                values=(size, modified),
                tags=("dir" if is_dir else "file",),
            )
            self.paths[iid] = (full, is_dir)

        self.path_var.set(self.path)
        self.title(f"Gerenciador de Arquivos - {self.path}")

    def on_double_click(self, _event):
        selected = self.tree.selection()
        if not selected:
            return
        full, is_dir = self.paths.get(selected[0], (None, False))
        if full is None:
            return
        if is_dir:
            self.navigate(full)
        else:
            self.open_file(full)

    def open_file(self, path):
        opener = shutil.which("xdg-open") or shutil.which("gio")
        if opener:
            subprocess.Popen([opener, path])
        else:
            messagebox.showinfo("Arquivo", f"Arquivo: {path}")


if __name__ == "__main__":
    FileManager().mainloop()
