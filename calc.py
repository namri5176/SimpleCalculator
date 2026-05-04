import tkinter as tk
import math

# ── Palette ──────────────────────────────────────────────────────────────────
BG          = "#0f0f0f"
DISPLAY_BG  = "#1a1a1a"
DISPLAY_FG  = "#f0f0f0"
HIST_FG     = "#555555"
BTN_NUM_BG  = "#1e1e1e"
BTN_NUM_FG  = "#e0e0e0"
BTN_OP_BG   = "#2a2a2a"
BTN_OP_FG   = "#c0c0c0"
BTN_ADV_BG  = "#1a1f2e"
BTN_ADV_FG  = "#7eb8f7"
BTN_EQ_BG   = "#e8ff47"
BTN_EQ_FG   = "#0f0f0f"
BTN_CLR_BG  = "#2e1a1a"
BTN_CLR_FG  = "#f77e7e"
HOVER_LIGHT = "#ffffff18"
RADIUS      = 10

# ── Rounded-button helper ─────────────────────────────────────────────────────
class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, bg, fg, command=None,
                 font=("Courier New", 16, "bold"), radius=RADIUS, **kwargs):
        super().__init__(parent, bg=BG, highlightthickness=0, **kwargs)
        self.command  = command
        self.bg       = bg
        self.fg       = fg
        self.text     = text
        self.font     = font
        self.radius   = radius
        self.bind("<Configure>", self._draw)
        self.bind("<ButtonRelease-1>", self._click)
        self.bind("<Enter>",  self._hover_on)
        self.bind("<Leave>",  self._hover_off)

    def _draw(self, event=None, hover=False):
        self.delete("all")
        w, h = self.winfo_width(), self.winfo_height()
        r = self.radius
        fill = self.bg
        self._round_rect(2, 2, w-2, h-2, r, fill)
        if hover:
            # draw a lighter version of the bg color instead of a transparent overlay
            self._round_rect(2, 2, w-2, h-2, r, self._lighten(self.bg))
        # always draw text last so it's never covered
        self.create_text(w//2, h//2, text=self.text,
                         fill=self.fg, font=self.font)

    def _lighten(self, hex_color):
        """Return a slightly lighter shade of the given hex color."""
        hex_color = hex_color.lstrip("#")
        r, g, b = (int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r = min(255, r + 35)
        g = min(255, g + 35)
        b = min(255, b + 35)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _round_rect(self, x1, y1, x2, y2, r, fill):
        self.create_arc(x1,   y1,   x1+2*r, y1+2*r, start=90,  extent=90,  fill=fill, outline="")
        self.create_arc(x2-2*r, y1, x2,     y1+2*r, start=0,   extent=90,  fill=fill, outline="")
        self.create_arc(x1,   y2-2*r, x1+2*r, y2,   start=180, extent=90,  fill=fill, outline="")
        self.create_arc(x2-2*r, y2-2*r, x2, y2,     start=270, extent=90,  fill=fill, outline="")
        self.create_rectangle(x1+r, y1,   x2-r, y2,   fill=fill, outline="")
        self.create_rectangle(x1,   y1+r, x2,   y2-r, fill=fill, outline="")

    def _click(self, event):
        if self.command:
            self.command()

    def _hover_on(self, event):
        self._draw(hover=True)

    def _hover_off(self, event):
        self._draw(hover=False)


# ── Main App ──────────────────────────────────────────────────────────────────
class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CALC")
        self.resizable(False, False)
        self.configure(bg=BG)

        self.expression = ""
        self.result_shown = False

        self._build_display()
        self._build_buttons()

    # ── Display ───────────────────────────────────────────────────────────────
    def _build_display(self):
        frame = tk.Frame(self, bg=DISPLAY_BG, padx=18, pady=14)
        frame.pack(fill="x", padx=12, pady=(16, 6))

        self.hist_var = tk.StringVar(value="")
        tk.Label(frame, textvariable=self.hist_var,
                 font=("Courier New", 11), fg=HIST_FG,
                 bg=DISPLAY_BG, anchor="e").pack(fill="x")

        self.disp_var = tk.StringVar(value="0")
        tk.Label(frame, textvariable=self.disp_var,
                 font=("Courier New", 34, "bold"), fg=DISPLAY_FG,
                 bg=DISPLAY_BG, anchor="e").pack(fill="x")

    # ── Button grid ──────────────────────────────────────────────────────────
    def _build_buttons(self):
        frame = tk.Frame(self, bg=BG)
        frame.pack(padx=12, pady=(0, 16))

        W, H = 72, 58

        def btn(text, bg, fg, r, c, cmd, colspan=1,
                font=("Courier New", 16, "bold")):
            b = RoundedButton(frame, text=text, bg=bg, fg=fg,
                              command=cmd, font=font,
                              width=W*colspan + 6*(colspan-1), height=H)
            b.grid(row=r, column=c, columnspan=colspan,
                   padx=3, pady=3, sticky="nsew")

        # Row 0 — advanced
        btn("√",   BTN_ADV_BG, BTN_ADV_FG, 0, 0, lambda: self._advanced("sqrt"))
        btn("x²",  BTN_ADV_BG, BTN_ADV_FG, 0, 1, lambda: self._advanced("sq"))
        btn("xʸ",  BTN_ADV_BG, BTN_ADV_FG, 0, 2, lambda: self._op("**"))
        btn("%",   BTN_ADV_BG, BTN_ADV_FG, 0, 3, lambda: self._advanced("mod"))

        # Row 1
        btn("AC",  BTN_CLR_BG, BTN_CLR_FG, 1, 0, self._clear)
        btn("+/-", BTN_OP_BG,  BTN_OP_FG,  1, 1, self._negate)
        btn("⌫",   BTN_OP_BG,  BTN_OP_FG,  1, 2, self._backspace)
        btn("÷",   BTN_OP_BG,  BTN_OP_FG,  1, 3, lambda: self._op("/"))

        # Row 2
        btn("7",   BTN_NUM_BG, BTN_NUM_FG, 2, 0, lambda: self._digit("7"))
        btn("8",   BTN_NUM_BG, BTN_NUM_FG, 2, 1, lambda: self._digit("8"))
        btn("9",   BTN_NUM_BG, BTN_NUM_FG, 2, 2, lambda: self._digit("9"))
        btn("×",   BTN_OP_BG,  BTN_OP_FG,  2, 3, lambda: self._op("*"))

        # Row 3
        btn("4",   BTN_NUM_BG, BTN_NUM_FG, 3, 0, lambda: self._digit("4"))
        btn("5",   BTN_NUM_BG, BTN_NUM_FG, 3, 1, lambda: self._digit("5"))
        btn("6",   BTN_NUM_BG, BTN_NUM_FG, 3, 2, lambda: self._digit("6"))
        btn("−",   BTN_OP_BG,  BTN_OP_FG,  3, 3, lambda: self._op("-"))

        # Row 4
        btn("1",   BTN_NUM_BG, BTN_NUM_FG, 4, 0, lambda: self._digit("1"))
        btn("2",   BTN_NUM_BG, BTN_NUM_FG, 4, 1, lambda: self._digit("2"))
        btn("3",   BTN_NUM_BG, BTN_NUM_FG, 4, 2, lambda: self._digit("3"))
        btn("+",   BTN_OP_BG,  BTN_OP_FG,  4, 3, lambda: self._op("+"))

        # Row 5
        btn("0",   BTN_NUM_BG, BTN_NUM_FG, 5, 0, lambda: self._digit("0"), colspan=2)
        btn(".",   BTN_NUM_BG, BTN_NUM_FG, 5, 2, lambda: self._digit("."))
        btn("=",   BTN_EQ_BG,  BTN_EQ_FG,  5, 3, self._equals)

    # ── Logic ─────────────────────────────────────────────────────────────────
    def _update(self):
        display = self.expression if self.expression else "0"
        # pretty-print operators
        pretty = (display.replace("*", "×").replace("/", "÷")
                         .replace("-", "−").replace("**", "^"))
        self.disp_var.set(pretty[-20:])   # cap length

    def _digit(self, d):
        if self.result_shown and d != ".":
            self.expression = ""
            self.result_shown = False
        if d == "." and "." in self.expression.split("*")[-1].split("+")[-1].split("-")[-1].split("/")[-1]:
            return
        self.expression += d
        self._update()

    def _op(self, op):
        self.result_shown = False
        if self.expression and self.expression[-1] in "+-*/":
            self.expression = self.expression[:-1]
        if self.expression:
            self.expression += op
            self._update()

    def _clear(self):
        self.expression = ""
        self.result_shown = False
        self.hist_var.set("")
        self.disp_var.set("0")

    def _backspace(self):
        self.expression = self.expression[:-1]
        self._update()

    def _negate(self):
        try:
            val = float(eval(self.expression))
            self.expression = str(-val)
            self._update()
        except:
            pass

    def _advanced(self, op):
        try:
            val = float(eval(self.expression)) if self.expression else 0
            if op == "sqrt":
                if val < 0:
                    self.disp_var.set("Error")
                    self.expression = ""
                    return
                result = math.sqrt(val)
                self.hist_var.set(f"√({val})")
            elif op == "sq":
                result = val ** 2
                self.hist_var.set(f"({val})²")
            elif op == "mod":
                result = val / 100
                self.hist_var.set(f"{val}%")
            self.expression = str(result if result != int(result) else int(result))
            self.result_shown = True
            self._update()
        except:
            self.disp_var.set("Error")
            self.expression = ""

    def _equals(self):
        try:
            self.hist_var.set(
                self.expression.replace("*", "×").replace("/", "÷")
                               .replace("-", "−").replace("**", "^") + " ="
            )
            result = eval(self.expression)
            result = result if result != int(result) else int(result)
            self.expression = str(result)
            self.disp_var.set(str(result)[-20:])
            self.result_shown = True
        except ZeroDivisionError:
            self.disp_var.set("÷ 0 Error")
            self.expression = ""
        except:
            self.disp_var.set("Error")
            self.expression = ""


if __name__ == "__main__":
    app = Calculator()
    app.mainloop()