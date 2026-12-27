#!/usr/bin/env python3
import codecs
import os
import re
import subprocess
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BIN = os.path.join(BASE_DIR, "mini_os")

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")

BUTTONS = [
    ("Ajuda", "help"),
    ("Processos", "ps"),
    ("Tick", "tick"),
    ("Schedule 12", "schedule 12"),
    ("Spawn worker", "spawn worker 12 64"),
    ("Motd", "cat /etc/motd"),
    ("Limpar", "__clear__"),
]


class MiniOsGui(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("mini-OS")
        self.geometry("980x620")
        self.configure(bg="#1e1e1e")

        self.proc = None
        self.decoder = codecs.getincrementaldecoder("utf-8")()
        self.os_alive = False
        self.exited = False

        self._build_ui()
        self._start_os()

    def _build_ui(self):
        sidebar = tk.Frame(self, bg="#2b2b2b", width=180)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="mini-OS",
            bg="#2b2b2b",
            fg="#7ee787",
            font=("DejaVu Sans Mono", 16, "bold"),
        ).pack(pady=(16, 8))

        for label, command in BUTTONS:
            tk.Button(
                sidebar,
                text=label,
                command=lambda c=command: self.send_command(c),
                bg="#3c3c3c",
                fg="#e6e6e6",
                activebackground="#4f4f4f",
                relief=tk.FLAT,
                padx=10,
                pady=6,
            ).pack(fill=tk.X, padx=12, pady=4)

        tk.Button(
            sidebar,
            text="Sair",
            command=self.send_exit,
            bg="#5a1f1f",
            fg="#ffffff",
            activebackground="#743030",
            relief=tk.FLAT,
            padx=10,
            pady=6,
        ).pack(fill=tk.X, padx=12, pady=(18, 4))

        main = tk.Frame(self, bg="#111111")
        main.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        term_frame = tk.Frame(main, bg="#111111")
        term_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(10, 6))

        self.term = tk.Text(
            term_frame,
            bg="#0c0c0c",
            fg="#b8ffb8",
            insertbackground="#b8ffb8",
            font=("DejaVu Sans Mono", 11),
            relief=tk.FLAT,
            wrap=tk.NONE,
            state=tk.DISABLED,
        )
        scroll = tk.Scrollbar(term_frame, command=self.term.yview)
        self.term.configure(yscrollcommand=scroll.set)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.term.pack(fill=tk.BOTH, expand=True)

        input_frame = tk.Frame(main, bg="#111111")
        input_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        tk.Label(
            input_frame,
            text=">",
            bg="#111111",
            fg="#7ee787",
            font=("DejaVu Sans Mono", 12, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.entry = tk.Entry(
            input_frame,
            bg="#1c1c1c",
            fg="#e6e6e6",
            insertbackground="#e6e6e6",
            font=("DejaVu Sans Mono", 11),
            relief=tk.FLAT,
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
        self.entry.bind("<Return>", lambda _event: self.send_command(self.entry.get()))
        self.entry.focus_set()

    def _start_os(self):
        try:
            self.proc = subprocess.Popen(
                [BIN],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                bufsize=0,
                cwd=BASE_DIR,
            )
        except FileNotFoundError:
            self._insert_text("[erro] binario nao encontrado. Execute 'make' primeiro.\n")
            return
        except OSError as exc:
            self._insert_text(f"[erro] nao foi possivel iniciar o mini-OS: {exc}\n")
            return

        os.set_blocking(self.proc.stdout.fileno(), False)
        self.os_alive = True
        self.after(50, self._poll_output)

    def _insert_text(self, text):
        clean = ANSI_RE.sub("", text)
        self.term.configure(state=tk.NORMAL)
        self.term.insert(tk.END, clean)
        self.term.see(tk.END)
        self.term.configure(state=tk.DISABLED)

    def _poll_output(self):
        if self.proc is None:
            return

        if self.proc.poll() is not None:
            if not self.exited:
                self.exited = True
                self.os_alive = False
                try:
                    rest = self.proc.stdout.read() or b""
                    if rest:
                        self._insert_text(self.decoder.decode(rest, final=True))
                except OSError:
                    pass
                self._insert_text("\n[mini-os encerrado]\n")
            return

        try:
            while True:
                chunk = os.read(self.proc.stdout.fileno(), 4096)
                if not chunk:
                    break
                self._insert_text(self.decoder.decode(chunk))
        except BlockingIOError:
            pass
        except OSError:
            pass

        self.after(50, self._poll_output)

    def send_command(self, command):
        command = command.strip()
        if not command:
            return

        if command == "__clear__":
            self._clear_term()
            return

        if command == "clear":
            self._clear_term()
            return

        if not self.os_alive or self.proc is None or self.proc.stdin is None:
            self._insert_text(f"\n[erro] mini-OS nao esta em execucao: {command}\n")
            return

        self._insert_text(command + "\n")
        try:
            self.proc.stdin.write(command.encode("utf-8") + b"\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError):
            self.os_alive = False
            self._insert_text("[erro] processo encerrado\n")
        finally:
            self.entry.delete(0, tk.END)
            self.entry.focus_set()

    def _clear_term(self):
        self.term.configure(state=tk.NORMAL)
        self.term.delete("1.0", tk.END)
        self.term.configure(state=tk.DISABLED)

    def send_exit(self):
        self.send_command("exit")
        self.after(400, self.destroy)


if __name__ == "__main__":
    app = MiniOsGui()
    app.mainloop()
