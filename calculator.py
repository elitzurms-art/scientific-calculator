# -*- coding: utf-8 -*-
"""
מחשבון מדעי / טריגונומטרי — אפליקציית חלון (tkinter).
כולל sin/cos/tan והופכיות, ln/log, שורש, חזקה, π, e, מעבר DEG/RAD.
תמיכה בעכבר ובמקלדת.
"""

import re
import math
import tkinter as tk
from tkinter import font as tkfont


class Calculator(tk.Tk):
    # ---------- צבעים ----------
    BG = "#1e1e2e"
    DISPLAY_BG = "#181825"
    DIGIT_BG = "#313244"
    DIGIT_FG = "#cdd6f4"
    OP_BG = "#f9a825"
    OP_FG = "#1e1e2e"
    FUNC_BG = "#45475a"
    FUNC_FG = "#cdd6f4"
    CLEAR_BG = "#f38ba8"
    CLEAR_FG = "#1e1e2e"
    EQ_BG = "#89b4fa"
    EQ_FG = "#1e1e2e"
    MODE_BG = "#cba6f7"
    MODE_FG = "#1e1e2e"

    FUNC_NAMES = {"sin", "cos", "tan", "asin", "acos", "atan", "ln", "log"}
    CONTINUE_KEYS = {"+", "−", "×", "÷", "^", "%", ")"}

    def __init__(self):
        super().__init__()
        self.title("מחשבון מדעי")
        self.configure(bg=self.BG)
        self.resizable(False, False)

        self.expression = ""
        self.just_evaluated = False
        self.angle_mode = "DEG"      # DEG או RAD
        self.mode_btn = None

        self._build_display()
        self._build_buttons()
        self._bind_keys()

        self.update_idletasks()
        w, h = self.winfo_width(), self.winfo_height()
        x = (self.winfo_screenwidth() - w) // 2
        y = (self.winfo_screenheight() - h) // 4
        self.geometry(f"+{x}+{y}")

    # ---------- תצוגה ----------
    def _build_display(self):
        frame = tk.Frame(self, bg=self.DISPLAY_BG)
        frame.pack(fill="both", padx=12, pady=(14, 6))

        top = tk.Frame(frame, bg=self.DISPLAY_BG)
        top.pack(fill="x", padx=10, pady=(8, 0))

        self.mode_ind = tk.StringVar(value=self.angle_mode)
        tk.Label(
            top, textvariable=self.mode_ind, anchor="w",
            bg=self.DISPLAY_BG, fg=self.MODE_BG,
            font=tkfont.Font(family="Segoe UI", size=11, weight="bold"),
        ).pack(side="left")

        self.history_var = tk.StringVar(value="")
        tk.Label(
            top, textvariable=self.history_var, anchor="e",
            bg=self.DISPLAY_BG, fg="#6c7086",
            font=tkfont.Font(family="Consolas", size=13),
        ).pack(side="right", fill="x", expand=True)

        self.result_var = tk.StringVar(value="0")
        tk.Label(
            frame, textvariable=self.result_var, anchor="e",
            bg=self.DISPLAY_BG, fg=self.DIGIT_FG,
            font=tkfont.Font(family="Consolas", size=30, weight="bold"),
            padx=10,
        ).pack(fill="x", pady=(0, 10))

    # ---------- כפתורים ----------
    def _build_buttons(self):
        container = tk.Frame(self, bg=self.BG)
        container.pack(padx=12, pady=(0, 14))
        btn_font = tkfont.Font(family="Segoe UI", size=14)

        # (טקסט, שורה, עמודה, סוג)
        layout = [
            # בלוק מדעי — עמודות 0-2
            ("DEG", 0, 0, "mode"), ("(", 0, 1, "func"),  (")", 0, 2, "func"),
            ("sin", 1, 0, "func"), ("asin", 1, 1, "func"), ("xʸ", 1, 2, "func"),
            ("cos", 2, 0, "func"), ("acos", 2, 1, "func"), ("√", 2, 2, "func"),
            ("tan", 3, 0, "func"), ("atan", 3, 1, "func"), ("ln", 3, 2, "func"),
            ("π", 4, 0, "func"),   ("e", 4, 1, "func"),    ("log", 4, 2, "func"),

            # בלוק מספרי — עמודות 3-6
            ("C", 0, 3, "clear"), ("⌫", 0, 4, "clear"), ("%", 0, 5, "op"), ("÷", 0, 6, "op"),
            ("7", 1, 3, "digit"), ("8", 1, 4, "digit"), ("9", 1, 5, "digit"), ("×", 1, 6, "op"),
            ("4", 2, 3, "digit"), ("5", 2, 4, "digit"), ("6", 2, 5, "digit"), ("−", 2, 6, "op"),
            ("1", 3, 3, "digit"), ("2", 3, 4, "digit"), ("3", 3, 5, "digit"), ("+", 3, 6, "op"),
            ("±", 4, 3, "digit"), ("0", 4, 4, "digit"), (".", 4, 5, "digit"), ("=", 4, 6, "eq"),
        ]

        style = {
            "digit": (self.DIGIT_BG, self.DIGIT_FG, "#585b70"),
            "op":    (self.OP_BG, self.OP_FG, "#ffb74d"),
            "func":  (self.FUNC_BG, self.FUNC_FG, "#585b70"),
            "clear": (self.CLEAR_BG, self.CLEAR_FG, "#f5a7c0"),
            "eq":    (self.EQ_BG, self.EQ_FG, "#a6c8ff"),
            "mode":  (self.MODE_BG, self.MODE_FG, "#d4bbfb"),
        }

        for i in range(5):
            container.rowconfigure(i, minsize=58)
        for j in range(7):
            container.columnconfigure(j, minsize=58)

        for text, r, c, kind in layout:
            bg, fg, active = style[kind]
            if kind == "mode":
                cmd = self.toggle_mode
            else:
                cmd = (lambda t=text: self.on_press(t))
            btn = tk.Button(
                container, text=text, font=btn_font,
                bg=bg, fg=fg, activebackground=active, activeforeground=fg,
                relief="flat", bd=0, cursor="hand2", command=cmd,
            )
            btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
            if kind == "mode":
                self.mode_btn = btn

    # ---------- מקלדת ----------
    def _bind_keys(self):
        for key in "0123456789.":
            self.bind(key, lambda e, k=key: self.on_press(k))
        self.bind("+", lambda e: self.on_press("+"))
        self.bind("-", lambda e: self.on_press("−"))
        self.bind("*", lambda e: self.on_press("×"))
        self.bind("/", lambda e: self.on_press("÷"))
        self.bind("%", lambda e: self.on_press("%"))
        self.bind("^", lambda e: self.on_press("xʸ"))
        self.bind("(", lambda e: self.on_press("("))
        self.bind(")", lambda e: self.on_press(")"))
        self.bind("<Return>", lambda e: self.on_press("="))
        self.bind("<KP_Enter>", lambda e: self.on_press("="))
        self.bind("=", lambda e: self.on_press("="))
        self.bind("<BackSpace>", lambda e: self.on_press("⌫"))
        self.bind("<Escape>", lambda e: self.on_press("C"))
        self.bind("<Delete>", lambda e: self.on_press("C"))

    # ---------- מצב זווית ----------
    def toggle_mode(self):
        self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
        self.mode_ind.set(self.angle_mode)
        if self.mode_btn is not None:
            self.mode_btn.config(text=self.angle_mode)

    # ---------- לוגיקה ----------
    def on_press(self, key):
        if key == "C":
            self.expression = ""
            self.just_evaluated = False
            self._refresh("0", "")
            return

        if key == "⌫":
            if self.just_evaluated:
                self.expression = ""
                self.just_evaluated = False
            self.expression = self.expression[:-1]
            self._refresh(self.expression or "0", "")
            return

        if key == "=":
            self._evaluate()
            return

        if key == "±":
            self._negate()
            return

        # אחרי חישוב: פעולה ממשיכה מהתוצאה, ערך חדש מתחיל מחדש
        if self.just_evaluated:
            if key in self.CONTINUE_KEYS:
                self.expression = self.result_var.get()
            else:
                self.expression = ""
            self.just_evaluated = False

        # קביעת הטקסט שנוסף לביטוי
        if key in self.FUNC_NAMES:
            add = key + "("
        elif key == "√":
            add = "√("
        elif key == "xʸ":
            add = "^"
        else:
            add = key

        self.expression += add
        self._refresh(self.expression, self.history_var.get())

    def _negate(self):
        if self.just_evaluated:
            self.expression = self.result_var.get()
            self.just_evaluated = False
        expr = self.expression
        if not expr:
            return
        # אם המספר האחרון כבר עטוף ב-(-...) — הסר את הסימן
        m2 = re.search(r"\(-(\d*\.?\d+)\)$", expr)
        if m2:
            self.expression = expr[: m2.start()] + m2.group(1)
        else:
            m = re.search(r"(\d*\.?\d+)$", expr)
            if not m:
                return
            self.expression = expr[: m.start()] + "(-" + m.group(1) + ")"
        self._refresh(self.expression or "0", self.history_var.get())

    def _namespace(self):
        """מחזיר את הפונקציות לחישוב לפי מצב הזווית הנוכחי."""
        if self.angle_mode == "DEG":
            return {
                "sin": lambda x: math.sin(math.radians(x)),
                "cos": lambda x: math.cos(math.radians(x)),
                "tan": lambda x: math.tan(math.radians(x)),
                "asin": lambda x: math.degrees(math.asin(x)),
                "acos": lambda x: math.degrees(math.acos(x)),
                "atan": lambda x: math.degrees(math.atan(x)),
                "ln": math.log, "log": math.log10,
                "sqrt": math.sqrt, "pi": math.pi, "e": math.e,
            }
        return {
            "sin": math.sin, "cos": math.cos, "tan": math.tan,
            "asin": math.asin, "acos": math.acos, "atan": math.atan,
            "ln": math.log, "log": math.log10,
            "sqrt": math.sqrt, "pi": math.pi, "e": math.e,
        }

    def _evaluate(self):
        if not self.expression:
            return
        expr = (
            self.expression
            .replace("×", "*")
            .replace("÷", "/")
            .replace("−", "-")
            .replace("√", "sqrt")
            .replace("^", "**")
            .replace("π", "pi")
            .replace("%", "/100")
        )
        try:
            result = eval(expr, {"__builtins__": {}}, self._namespace())
        except ZeroDivisionError:
            self._show_error("לא ניתן לחלק ב-0")
            return
        except (ValueError, OverflowError):
            self._show_error("מחוץ לתחום")
            return
        except Exception:
            self._show_error("שגיאה")
            return

        if isinstance(result, complex):
            self._show_error("שגיאה")
            return
        if isinstance(result, float):
            result = round(result, 10)
            if result == int(result):
                result = int(result)

        self._refresh(str(result), self.expression + " =")
        self.just_evaluated = True

    def _show_error(self, msg):
        self._refresh(msg, self.expression)
        self.expression = ""
        self.just_evaluated = True

    def _refresh(self, result_text, history_text):
        self.result_var.set(result_text)
        self.history_var.set(history_text)


if __name__ == "__main__":
    Calculator().mainloop()
