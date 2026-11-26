import tkinter as tk
import json
import os
import ctypes
from ctypes import wintypes
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
from planner_data import DAYS

STATE_FILE = os.path.join(BASE_DIR, "progress.json")

# ── Palette ─────────────────────────────────────────────
BG         = "#0d0d0d"
CARD       = "#181818"
BORDER     = "#2e2e2e"
WHITE      = "#ffffff"
GREY       = "#888888"
DIM        = "#444444"
# ────────────────────────────────────────────────────────

GWL_EXSTYLE      = -20
WS_EX_APPWINDOW  = 0x00040000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000

user32 = ctypes.windll.user32


def set_toolbar_window(hwnd):
    """Hide from taskbar, never steal focus."""
    style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
    style = (style | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE) & ~WS_EX_APPWINDOW
    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style)


class Widget:
    WIDTH = 310

    def __init__(self):
        self.root = tk.Tk()
        self.root.withdraw()                    # hide while building
        self.root.overrideredirect(True)        # no title bar
        self.root.configure(bg=BORDER)
        self.root.attributes("-topmost", True)  # always on top
        self.root.attributes("-alpha", 0.97)

        self.state   = self._load()
        self._drag_x = self._drag_y = 0

        # Build UI
        self.inner = tk.Frame(self.root, bg=BG, padx=12, pady=10)
        self.inner.pack(fill="both", expand=True, padx=1, pady=1)

        self._render()

        # Position (saved or default: top-right)
        sw = self.root.winfo_screenwidth()
        x  = self.state.get("x") or (sw - self.WIDTH - 20)
        y  = self.state.get("y") or 40
        self.root.geometry(f"+{int(x)}+{int(y)}")

        self.root.update_idletasks()
        self.root.deiconify()           # now show

        # Windows: remove from taskbar after window is real
        hwnd = int(self.root.frame(), 16)
        set_toolbar_window(hwnd)
        # Re-assert topmost after style change
        SWP_NOMOVE = 0x0002; SWP_NOSIZE = 0x0001; SWP_NOACTIVATE = 0x0010
        HWND_TOPMOST = -1
        user32.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                            SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

        self.root.mainloop()

    # ── State ────────────────────────────────────────────
    def _load(self):
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"completed": [], "tasks": {}, "x": None, "y": None}

    def _save(self):
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2)

    # ── Helpers ──────────────────────────────────────────
    def _today_idx(self):
        done = set(self.state.get("completed", []))
        for i, d in enumerate(DAYS):
            if d["day"] not in done:
                return i
        return None

    def _fix_height(self):
        self.root.update_idletasks()
        h = self.inner.winfo_reqheight() + 2
        x = self.root.winfo_x(); y = self.root.winfo_y()
        self.root.geometry(f"{self.WIDTH}x{h}+{x}+{y}")

    # ── Drag ─────────────────────────────────────────────
    def _drag_start(self, e): self._drag_x = e.x; self._drag_y = e.y

    def _drag_move(self, e):
        x = self.root.winfo_x() + e.x - self._drag_x
        y = self.root.winfo_y() + e.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")
        self.state["x"] = x; self.state["y"] = y; self._save()

    # ── Render ───────────────────────────────────────────
    def _clear(self):
        for w in self.inner.winfo_children():
            w.destroy()

    def _render(self):
        self._clear()
        done  = len(self.state.get("completed", []))
        idx   = self._today_idx()

        # ── Header ──────────────────────────────────────
        hdr = tk.Frame(self.inner, bg=BG)
        hdr.pack(fill="x", pady=(0, 6))
        hdr.bind("<Button-1>", self._drag_start)
        hdr.bind("<B1-Motion>", self._drag_move)

        label_text = f"DAY {DAYS[idx]['day']:02d} / 30" if idx is not None else "COMPLETE ✓"
        tk.Label(hdr, text=label_text,
                 font=("Consolas", 9, "bold"), fg=WHITE, bg=BG).pack(side="left")
        for w in hdr.winfo_children():
            w.bind("<Button-1>", self._drag_start)
            w.bind("<B1-Motion>", self._drag_move)

        close = tk.Label(hdr, text="✕", font=("Segoe UI", 9),
                         fg=DIM, bg=BG, cursor="hand2")
        close.pack(side="right")
        close.bind("<Button-1>", lambda e: self.root.destroy())

        # ── Progress bar ─────────────────────────────────
        bar_bg = tk.Frame(self.inner, bg=BORDER, height=1)
        bar_bg.pack(fill="x", pady=(0, 10))
        pct = done / 30
        if pct > 0:
            tk.Frame(bar_bg, bg=WHITE, height=1,
                     width=int((self.WIDTH - 26) * pct)).place(x=0, y=0)

        # ── All done ─────────────────────────────────────
        if idx is None:
            tk.Label(self.inner, text="All 30 days completed!",
                     font=("Segoe UI", 10, "bold"), fg=WHITE, bg=BG,
                     anchor="w").pack(fill="x", pady=(4, 4))
            rst = tk.Label(self.inner, text="↺  Reset planner",
                           font=("Consolas", 8, "underline"),
                           fg=GREY, bg=BG, cursor="hand2", anchor="w")
            rst.pack(fill="x")
            rst.bind("<Button-1>", lambda e: self._reset())
            self._fix_height()
            return

        # ── Current day ──────────────────────────────────
        day = DAYS[idx]
        tk.Label(self.inner,
                 text=f"{day['date']}  ·  {day['week']}",
                 font=("Consolas", 7), fg=GREY, bg=BG, anchor="w").pack(fill="x")

        tk.Label(self.inner, text=day["title"],
                 font=("Segoe UI", 11, "bold"), fg=WHITE, bg=BG,
                 anchor="w", wraplength=self.WIDTH - 28,
                 justify="left").pack(fill="x", pady=(3, 10))

        checked = set(self.state.setdefault("tasks", {})
                                .get(str(day["day"]), []))

        for t_i, task in enumerate(day["tasks"]):
            done_t = t_i in checked
            row = tk.Frame(self.inner, bg=CARD, padx=8, pady=7, cursor="hand2")
            row.pack(fill="x", pady=(0, 5))

            box = tk.Label(row,
                           text="▪" if done_t else "▫",
                           font=("Segoe UI", 10), fg=WHITE if done_t else GREY,
                           bg=CARD)
            box.pack(side="left", anchor="nw", padx=(0, 7))

            tag = tk.Label(row,
                           text=f"[{task['label']}]",
                           font=("Consolas", 7, "bold"),
                           fg=DIM if done_t else WHITE, bg=CARD)
            tag.pack(side="left", anchor="nw", padx=(0, 4))

            body_font = ("Segoe UI", 9, "overstrike") if done_t else ("Segoe UI", 9)
            body = tk.Label(row, text=task["text"],
                            font=body_font,
                            fg=DIM if done_t else GREY,
                            bg=CARD, wraplength=self.WIDTH - 100,
                            justify="left", anchor="nw")
            body.pack(side="left", fill="x", expand=True)

            for w in (row, box, tag, body):
                w.bind("<Button-1>",
                       lambda e, d=day["day"], i=t_i: self._toggle(d, i))

        self._fix_height()

    def _toggle(self, day_num, task_idx):
        key     = str(day_num)
        checked = set(self.state["tasks"].get(key, []))
        if task_idx in checked:
            checked.discard(task_idx)
        else:
            checked.add(task_idx)
        self.state["tasks"][key] = sorted(checked)

        day_obj = next(d for d in DAYS if d["day"] == day_num)
        if len(checked) == len(day_obj["tasks"]):
            if day_num not in self.state["completed"]:
                self.state["completed"].append(day_num)
        else:
            self.state["completed"] = [d for d in self.state["completed"]
                                        if d != day_num]
        self._save()
        self._render()

    def _reset(self):
        self.state["completed"] = []
        self.state["tasks"]     = {}
        self._save()
        self._render()


if __name__ == "__main__":
    Widget()
