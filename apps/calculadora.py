#!/usr/bin/env python3
import re
import tkinter as tk


TOKEN_RE = re.compile(r"\d+(?:\.\d+)?|\.\d+|[+\-*/()]")


def tokenize(text):
    tokens = []
    pos = 0
    while pos < len(text):
        if text[pos].isspace():
            pos += 1
            continue
        match = TOKEN_RE.match(text, pos)
        if not match:
            raise ValueError("expressao invalida")
        token = match.group(0)
        tokens.append(float(token) if any(c.isdigit() for c in token) else token)
        pos = match.end()
    return tokens


class Parser:
    def __init__(self, text):
        self.tokens = tokenize(text)
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def take(self):
        token = self.peek()
        self.pos += 1
        return token

    def parse(self):
        value = self.expr()
        if self.pos != len(self.tokens):
            raise ValueError("expressao invalida")
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            rhs = self.term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def term(self):
        value = self.factor()
        while self.peek() in ("*", "/"):
            op = self.take()
            rhs = self.factor()
            if op == "*":
                value *= rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError
                value /= rhs
        return value

    def factor(self):
        token = self.peek()
        if token == "-":
            self.take()
            return -self.factor()
        if token == "+":
            self.take()
            return self.factor()
        if token == "(":
            self.take()
            value = self.expr()
            if self.take() != ")":
                raise ValueError("parentese nao fechado")
            return value
        if isinstance(token, float):
            self.take()
            return token
        raise ValueError("expressao invalida")


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora")
        self.geometry("340x460")
        self.resizable(False, False)

        self.expression = tk.StringVar(value="")
        display = tk.Entry(
            self,
            textvariable=self.expression,
            font=("DejaVu Sans Mono", 22),
            justify="right",
            state="readonly",
            readonlybackground="#ffffff",
        )
        display.grid(row=0, column=0, columnspan=4, sticky="nsew", padx=10, pady=(10, 6), ipady=8)

        buttons = [
            ("C", self.clear), ("⌫", self.backspace), ("(", self.insert), (")", self.insert),
            ("7", self.insert), ("8", self.insert), ("9", self.insert), ("/", self.insert),
            ("4", self.insert), ("5", self.insert), ("6", self.insert), ("*", self.insert),
            ("1", self.insert), ("2", self.insert), ("3", self.insert), ("-", self.insert),
            ("0", self.insert), (".", self.insert), ("=", self.equals), ("+", self.insert),
        ]

        for index, (label, action) in enumerate(buttons):
            row = 1 + index // 4
            col = index % 4
            tk.Button(
                self,
                text=label,
                command=lambda a=action, l=label: a(l),
                font=("DejaVu Sans Mono", 16),
                height=2,
            ).grid(row=row, column=col, sticky="nsew", padx=4, pady=4)

        for c in range(4):
            self.columnconfigure(c, weight=1)
        for r in range(1, 6):
            self.rowconfigure(r, weight=1)

        self.bind("<Return>", lambda _event: self.equals("="))
        self.bind("<Escape>", lambda _event: self.clear("C"))

    def insert(self, text):
        current = self.expression.get()
        self.expression.set(current + text)

    def backspace(self, _text=""):
        current = self.expression.get()
        self.expression.set(current[:-1])

    def clear(self, _text=""):
        self.expression.set("")

    def equals(self, _text=""):
        text = self.expression.get()
        if not text:
            return
        try:
            value = Parser(text).parse()
        except ZeroDivisionError:
            self.expression.set("erro: divisao por zero")
            return
        except (ValueError, IndexError):
            self.expression.set("erro")
            return

        if value == int(value):
            result = str(int(value))
        else:
            result = f"{value:.10f}".rstrip("0").rstrip(".")
        self.expression.set(result)


if __name__ == "__main__":
    Calculator().mainloop()
