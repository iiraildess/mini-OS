#!/usr/bin/env python3
import os
import tkinter as tk
from tkinter import filedialog, messagebox


class NotepadApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bloco de Notas - sem título")
        self.geometry("760x520")

        self.file_path = None

        menubar = tk.Menu(self)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Novo", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Abrir...", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Salvar", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_command(label="Salvar como...", command=self.save_as, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="Sair", command=self.destroy)
        menubar.add_cascade(label="Arquivo", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Desfazer", command=lambda: self.text.event_generate("<<Undo>>"), accelerator="Ctrl+Z")
        edit_menu.add_command(label="Recortar", command=lambda: self.text.event_generate("<<Cut>>"), accelerator="Ctrl+X")
        edit_menu.add_command(label="Copiar", command=lambda: self.text.event_generate("<<Copy>>"), accelerator="Ctrl+C")
        edit_menu.add_command(label="Colar", command=lambda: self.text.event_generate("<<Paste>>"), accelerator="Ctrl+V")
        edit_menu.add_command(label="Selecionar tudo", command=self.select_all, accelerator="Ctrl+A")
        menubar.add_cascade(label="Editar", menu=edit_menu)
        self.config(menu=menubar)

        self.text = tk.Text(self, wrap=tk.WORD, undo=True, font=("DejaVu Sans Mono", 11))
        scroll = tk.Scrollbar(self, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.text.pack(fill=tk.BOTH, expand=True)

        self.status = tk.Label(self, text="Pronto", anchor=tk.W, bd=1, relief=tk.SUNKEN)
        self.status.pack(fill=tk.X)

        self.text.bind("<<Modified>>", self._on_modified)
        self.bind("<Control-n>", lambda _e: self.new_file())
        self.bind("<Control-o>", lambda _e: self.open_file())
        self.bind("<Control-s>", lambda _e: self.save_file())
        self.bind("<Control-S>", lambda _e: self.save_as())
        self.bind("<Control-a>", lambda _e: self.select_all())

    def set_title(self):
        name = os.path.basename(self.file_path) if self.file_path else "sem título"
        self.title(f"Bloco de Notas - {name}")

    def _on_modified(self, _event=None):
        if self.text.edit_modified():
            self.status.config(text="Modificado")
            self.text.edit_modified(False)

    def new_file(self):
        self.text.delete("1.0", tk.END)
        self.file_path = None
        self.set_title()
        self.status.config(text="Pronto")

    def open_file(self):
        path = filedialog.askopenfilename(
            title="Abrir arquivo",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
        except OSError as exc:
            messagebox.showerror("Erro", f"Não foi possível abrir o arquivo:\n{exc}")
            return

        self.text.delete("1.0", tk.END)
        self.text.insert("1.0", content)
        self.file_path = path
        self.set_title()
        self.status.config(text="Pronto")

    def save_file(self):
        if self.file_path:
            self._write(self.file_path)
        else:
            self.save_as()

    def save_as(self):
        path = filedialog.asksaveasfilename(
            title="Salvar como",
            defaultextension=".txt",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
        )
        if not path:
            return
        self.file_path = path
        self._write(path)

    def _write(self, path):
        try:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.text.get("1.0", tk.END))
        except OSError as exc:
            messagebox.showerror("Erro", f"Não foi possível salvar o arquivo:\n{exc}")
            return
        self.set_title()
        self.status.config(text="Pronto")

    def select_all(self):
        self.text.tag_add(tk.SEL, "1.0", tk.END)
        self.text.mark_set(tk.INSERT, "1.0")
        self.text.see(tk.INSERT)


if __name__ == "__main__":
    NotepadApp().mainloop()
