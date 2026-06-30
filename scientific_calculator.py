"""
Scientific Calculator
=====================
A feature-rich, good-looking scientific calculator built with Python's
standard Tkinter library (no external dependencies required).

Features:
- Basic arithmetic: + - * / % ()
- Scientific functions: sin, cos, tan, asin, acos, atan, log, ln, sqrt, cbrt,
  x^y, x^2, x^3, 1/x, n!, exp, pi, e, |x|
- DEG / RAD toggle for trigonometric functions
- Memory functions: MC, MR, M+, M-, MS
- History panel showing previous calculations
- Keyboard support (type numbers/operators, Enter = evaluate, Esc = clear)
- Modern dark-themed, responsive layout
- Error handling (division by zero, invalid expressions, domain errors)

Run with:
    python scientific_calculator.py
"""

import tkinter as tk
from tkinter import font as tkfont
import math


class ScientificCalculator(tk.Tk):
    # ---------- Color palette (modern dark theme) ----------
    BG_MAIN = "#1e1f29"
    BG_DISPLAY = "#14151c"
    BG_HISTORY = "#181922"
    FG_DISPLAY = "#ffffff"
    FG_EXPR = "#9aa0b3"

    BTN_NUM = "#2b2d3e"
    BTN_NUM_HOVER = "#3a3d54"
    BTN_OP = "#ff9f43"
    BTN_OP_HOVER = "#ffb86b"
    BTN_FUNC = "#3d4159"
    BTN_FUNC_HOVER = "#4d5274"
    BTN_EQUAL = "#5b6dff"
    BTN_EQUAL_HOVER = "#7686ff"
    BTN_CLEAR = "#e15554"
    BTN_CLEAR_HOVER = "#ff6f6e"
    FG_BTN = "#f5f6fa"

    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.geometry("520x720")
        self.minsize(480, 680)
        self.configure(bg=self.BG_MAIN)

        # ---------- State ----------
        self.expression = ""          # what is shown / being built
        self.memory = 0.0
        self.angle_mode = tk.StringVar(value="DEG")  # DEG or RAD
        self.history = []

        # ---------- Fonts ----------
        self.font_display = tkfont.Font(family="Helvetica", size=34, weight="bold")
        self.font_expr = tkfont.Font(family="Helvetica", size=14)
        self.font_btn = tkfont.Font(family="Helvetica", size=14, weight="bold")
        self.font_btn_small = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.font_history = tkfont.Font(family="Helvetica", size=10)

        self._build_layout()
        self._bind_keys()

    # ------------------------------------------------------------------
    # LAYOUT
    # ------------------------------------------------------------------
    def _build_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self._build_top_bar()
        self._build_display()
        self._build_buttons()

    def _build_top_bar(self):
        bar = tk.Frame(self, bg=self.BG_MAIN, height=36)
        bar.grid(row=0, column=0, sticky="ew", padx=14, pady=(10, 0))

        title = tk.Label(bar, text="Scientific Calculator", bg=self.BG_MAIN,
                          fg=self.FG_EXPR, font=("Helvetica", 12, "bold"))
        title.pack(side="left")

        # DEG / RAD toggle
        mode_frame = tk.Frame(bar, bg=self.BG_MAIN)
        mode_frame.pack(side="right")

        self.mode_btn = tk.Button(mode_frame, textvariable=self.angle_mode,
                                   command=self._toggle_angle_mode,
                                   bg=self.BTN_FUNC, fg=self.FG_BTN,
                                   activebackground=self.BTN_FUNC_HOVER,
                                   font=self.font_btn_small, relief="flat",
                                   width=6, bd=0, cursor="hand2")
        self.mode_btn.pack(side="right", padx=(6, 0))

    def _build_display(self):
        display_frame = tk.Frame(self, bg=self.BG_DISPLAY)
        display_frame.grid(row=0, column=0, sticky="nsew", padx=14, pady=(36, 8))
        # placed visually below top bar using pady offset; main display below

        container = tk.Frame(self, bg=self.BG_DISPLAY)
        container.grid(row=1, column=0, sticky="nsew", padx=14, pady=(0, 8))
        container.grid_rowconfigure(1, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # History panel (small, scrollable text)
        hist_wrap = tk.Frame(container, bg=self.BG_HISTORY)
        hist_wrap.grid(row=0, column=0, sticky="nsew", pady=(0, 6))

        self.history_text = tk.Text(hist_wrap, height=4, bg=self.BG_HISTORY,
                                     fg=self.FG_EXPR, font=self.font_history,
                                     relief="flat", state="disabled", wrap="none",
                                     bd=0, padx=10, pady=6)
        self.history_text.pack(fill="both", expand=True)

        # Expression (smaller, top of display)
        self.expr_label = tk.Label(container, text="", anchor="e",
                                    bg=self.BG_DISPLAY, fg=self.FG_EXPR,
                                    font=self.font_expr, padx=16)
        self.expr_label.grid(row=1, column=0, sticky="sew")

        # Main result/input display
        self.display_var = tk.StringVar(value="0")
        self.display_label = tk.Label(container, textvariable=self.display_var,
                                       anchor="e", bg=self.BG_DISPLAY,
                                       fg=self.FG_DISPLAY, font=self.font_display,
                                       padx=16)
        self.display_label.grid(row=2, column=0, sticky="sew")

        container.grid_rowconfigure(2, weight=1)

    def _build_buttons(self):
        btn_frame = tk.Frame(self, bg=self.BG_MAIN)
        btn_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=10)
        self.grid_rowconfigure(2, weight=3)

        # Configure a 10-row x 5-col grid
        for c in range(5):
            btn_frame.grid_columnconfigure(c, weight=1, uniform="col")
        for r in range(8):
            btn_frame.grid_rowconfigure(r, weight=1, uniform="row")

        # (label, action, type, row, col, colspan)
        # type: num, op, func, equal, clear
        buttons = [
            ("MC", lambda: self._memory_clear(), "func", 0, 0, 1),
            ("MR", lambda: self._memory_recall(), "func", 0, 1, 1),
            ("M+", lambda: self._memory_add(), "func", 0, 2, 1),
            ("M-", lambda: self._memory_sub(), "func", 0, 3, 1),
            ("MS", lambda: self._memory_store(), "func", 0, 4, 1),

            ("sin", lambda: self._insert_func("sin("), "func", 1, 0, 1),
            ("cos", lambda: self._insert_func("cos("), "func", 1, 1, 1),
            ("tan", lambda: self._insert_func("tan("), "func", 1, 2, 1),
            ("π", lambda: self._insert("pi"), "func", 1, 3, 1),
            ("e", lambda: self._insert("e"), "func", 1, 4, 1),

            ("asin", lambda: self._insert_func("asin("), "func", 2, 0, 1),
            ("acos", lambda: self._insert_func("acos("), "func", 2, 1, 1),
            ("atan", lambda: self._insert_func("atan("), "func", 2, 2, 1),
            ("x²", lambda: self._insert("**2"), "func", 2, 3, 1),
            ("x³", lambda: self._insert("**3"), "func", 2, 4, 1),

            ("log", lambda: self._insert_func("log10("), "func", 3, 0, 1),
            ("ln", lambda: self._insert_func("log("), "func", 3, 1, 1),
            ("√", lambda: self._insert_func("sqrt("), "func", 3, 2, 1),
            ("∛", lambda: self._insert_func("cbrt("), "func", 3, 3, 1),
            ("x^y", lambda: self._insert("**"), "func", 3, 4, 1),

            ("1/x", lambda: self._insert_func("inv("), "func", 4, 0, 1),
            ("n!", lambda: self._insert_func("fact("), "func", 4, 1, 1),
            ("|x|", lambda: self._insert_func("abs("), "func", 4, 2, 1),
            ("(", lambda: self._insert("("), "func", 4, 3, 1),
            (")", lambda: self._insert(")"), "func", 4, 4, 1),

            ("C", self._clear_all, "clear", 5, 0, 1),
            ("⌫", self._backspace, "clear", 5, 1, 1),
            ("%", lambda: self._insert("%"), "op", 5, 2, 1),
            ("÷", lambda: self._insert("/"), "op", 5, 3, 1),
            ("×", lambda: self._insert("*"), "op", 5, 4, 1),

            ("7", lambda: self._insert("7"), "num", 6, 0, 1),
            ("8", lambda: self._insert("8"), "num", 6, 1, 1),
            ("9", lambda: self._insert("9"), "num", 6, 2, 1),
            ("-", lambda: self._insert("-"), "op", 6, 3, 1),
            ("EXP", lambda: self._insert("e"), "func", 6, 4, 1),

            ("4", lambda: self._insert("4"), "num", 7, 0, 1),
            ("5", lambda: self._insert("5"), "num", 7, 1, 1),
            ("6", lambda: self._insert("6"), "num", 7, 2, 1),
            ("+", lambda: self._insert("+"), "op", 7, 3, 1),
            ("=", self._evaluate, "equal", 7, 4, 2),  # spans into next row visually
        ]

        for (label, cmd, kind, r, c, span) in buttons:
            self._make_button(btn_frame, label, cmd, kind, r, c, span)

        # Bottom row: 1 2 3 0 . =
        bottom_buttons = [
            ("1", lambda: self._insert("1"), "num", 8, 0, 1),
            ("2", lambda: self._insert("2"), "num", 8, 1, 1),
            ("3", lambda: self._insert("3"), "num", 8, 2, 1),
            ("0", lambda: self._insert("0"), "num", 9, 0, 2),
            (".", lambda: self._insert("."), "num", 9, 2, 1),
            ("=", self._evaluate, "equal", 8, 3, 2),
        ]
        for c in range(5):
            btn_frame.grid_columnconfigure(c, weight=1, uniform="col")
        for r in range(10):
            btn_frame.grid_rowconfigure(r, weight=1, uniform="row")

        for (label, cmd, kind, r, c, span) in bottom_buttons:
            self._make_button(btn_frame, label, cmd, kind, r, c, span)

    def _make_button(self, parent, label, command, kind, row, col, colspan=1):
        colors = {
            "num": (self.BTN_NUM, self.BTN_NUM_HOVER),
            "op": (self.BTN_OP, self.BTN_OP_HOVER),
            "func": (self.BTN_FUNC, self.BTN_FUNC_HOVER),
            "equal": (self.BTN_EQUAL, self.BTN_EQUAL_HOVER),
            "clear": (self.BTN_CLEAR, self.BTN_CLEAR_HOVER),
        }
        bg, hover = colors.get(kind, (self.BTN_NUM, self.BTN_NUM_HOVER))
        font = self.font_btn if kind in ("num", "op", "equal", "clear") else self.font_btn_small

        btn = tk.Button(parent, text=label, command=command, bg=bg, fg=self.FG_BTN,
                         activebackground=hover, activeforeground=self.FG_BTN,
                         font=font, relief="flat", bd=0, cursor="hand2")
        btn.grid(row=row, column=col, columnspan=colspan, sticky="nsew", padx=4, pady=4)

        def on_enter(e, b=btn, h=hover):
            b.configure(bg=h)

        def on_leave(e, b=btn, c=bg):
            b.configure(bg=c)

        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    # ------------------------------------------------------------------
    # KEYBOARD SUPPORT
    # ------------------------------------------------------------------
    def _bind_keys(self):
        self.bind("<Key>", self._on_keypress)
        self.bind("<Return>", lambda e: self._evaluate())
        self.bind("<KP_Enter>", lambda e: self._evaluate())
        self.bind("<BackSpace>", lambda e: self._backspace())
        self.bind("<Escape>", lambda e: self._clear_all())

    def _on_keypress(self, event):
        allowed = "0123456789.+-*/()%"
        if event.char in allowed:
            self._insert(event.char)

    # ------------------------------------------------------------------
    # CORE LOGIC
    # ------------------------------------------------------------------
    def _toggle_angle_mode(self):
        self.angle_mode.set("RAD" if self.angle_mode.get() == "DEG" else "DEG")

    def _insert(self, value):
        self.expression += str(value)
        self._refresh_display()

    def _insert_func(self, func_text):
        self.expression += func_text
        self._refresh_display()

    def _refresh_display(self):
        shown = self.expression if self.expression else "0"
        self.expr_label.config(text=shown)
        self.display_var.set(shown[-22:] if shown else "0")

    def _clear_all(self):
        self.expression = ""
        self.display_var.set("0")
        self.expr_label.config(text="")

    def _backspace(self):
        self.expression = self.expression[:-1]
        self._refresh_display()

    # ---- Memory ----
    def _memory_clear(self):
        self.memory = 0.0

    def _memory_recall(self):
        self._insert(self._fmt(self.memory))

    def _memory_add(self):
        try:
            self.memory += float(self._safe_eval(self.expression))
        except Exception:
            pass

    def _memory_sub(self):
        try:
            self.memory -= float(self._safe_eval(self.expression))
        except Exception:
            pass

    def _memory_store(self):
        try:
            self.memory = float(self._safe_eval(self.expression))
        except Exception:
            pass

    # ---- Math helpers exposed to the expression evaluator ----
    def _safe_eval(self, expr):
        if not expr:
            return 0

        deg_mode = self.angle_mode.get() == "DEG"

        def maybe_to_rad(x):
            return math.radians(x) if deg_mode else x

        def maybe_from_rad(x):
            return math.degrees(x) if deg_mode else x

        safe_names = {
            "sin": lambda x: math.sin(maybe_to_rad(x)),
            "cos": lambda x: math.cos(maybe_to_rad(x)),
            "tan": lambda x: math.tan(maybe_to_rad(x)),
            "asin": lambda x: maybe_from_rad(math.asin(x)),
            "acos": lambda x: maybe_from_rad(math.acos(x)),
            "atan": lambda x: maybe_from_rad(math.atan(x)),
            "log": math.log,        # natural log (ln)
            "log10": math.log10,    # base-10 log
            "sqrt": math.sqrt,
            "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
            "fact": lambda x: math.factorial(int(x)),
            "abs": abs,
            "inv": lambda x: 1 / x,
            "pi": math.pi,
            "e": math.e,
            "__builtins__": {},
        }

        # Replace caret just in case, and percentage handling (basic: % as /100 when standalone)
        cleaned = expr.replace("^", "**")
        result = eval(cleaned, safe_names, {})
        return result

    @staticmethod
    def _fmt(value):
        if isinstance(value, float):
            if value.is_integer():
                return str(int(value))
            return f"{value:.10g}"
        return str(value)

    def _evaluate(self):
        if not self.expression:
            return
        try:
            result = self._safe_eval(self.expression)
            formatted = self._fmt(result)
            self._add_history(self.expression, formatted)
            self.expr_label.config(text=self.expression + " =")
            self.display_var.set(formatted[:22])
            self.expression = formatted
        except ZeroDivisionError:
            self._show_error("Cannot divide by zero")
        except (SyntaxError, NameError, TypeError):
            self._show_error("Invalid expression")
        except ValueError:
            self._show_error("Math domain error")
        except Exception:
            self._show_error("Error")

    def _show_error(self, message):
        self.display_var.set(message)
        self.expression = ""

    def _add_history(self, expr, result):
        self.history.append(f"{expr} = {result}")
        self.history = self.history[-50:]
        self.history_text.config(state="normal")
        self.history_text.delete("1.0", "end")
        for line in self.history[-6:]:
            self.history_text.insert("end", line + "\n")
        self.history_text.see("end")
        self.history_text.config(state="disabled")


if __name__ == "__main__":
    app = ScientificCalculator()
    app.mainloop()