import tkinter as tk
import json, os, sys

BASE = r"d:\widget"
sys.path.insert(0, BASE)
from planner_data import DAYS

# Insert a TEST day for today (day 0)
TEST_DAY = {
    "day": 0,
    "date": "Thu 26 Nov",
    "week": "TEST · Today",
    "title": "Widget Test — Today",
    "tasks": [
        {"label": "TEST",  "text": "Click me! If you see this, the widget works."},
        {"label": "SETUP", "text": "Tick both tasks to advance to Day 1 tomorrow."},
    ],
}
ALL_DAYS = [TEST_DAY] + DAYS

STATE = os.path.join(BASE, "progress.json")
BG, CARD, WHITE, GREY, DIM, BORDER = "#0d0d0d","#161616","#ffffff","#888","#3a3a3a","#272727"
W = 310

def load():
    try:
        with open(STATE) as f: return json.load(f)
    except: return {"completed":[], "tasks":{}}

def save(st):
    with open(STATE, "w") as f: json.dump(st, f, indent=2)

class App:
    def __init__(self):
        self.st = load()
        self.root = tk.Tk()
        self.root.title("DSA Planner")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=BORDER)
        self.root.attributes("-alpha", 0.97)

        # Place top-right
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{W}x200+{sw-W-18}+40")

        self.canvas = tk.Frame(self.root, bg=BG, padx=0, pady=0)
        self.canvas.pack(fill="both", expand=True, padx=1, pady=1)

        self._dx = self._dy = 0
        self.render()
        self.root.mainloop()

    def drag_start(self, e): self._dx=e.x; self._dy=e.y
    def drag_move(self, e):
        x = self.root.winfo_x()+e.x-self._dx
        y = self.root.winfo_y()+e.y-self._dy
        self.root.geometry(f"+{x}+{y}")

    def today_idx(self):
        done = set(self.st.get("completed",[]))
        for i,d in enumerate(ALL_DAYS):
            if d["day"] not in done: return i
        return None

    def toggle(self, day_num, ti):
        k = str(day_num)
        arr = self.st.setdefault("tasks",{}).setdefault(k,[])
        if ti in arr: arr.remove(ti)
        else: arr.append(ti)
        day = next(d for d in ALL_DAYS if d["day"]==day_num)
        comp = self.st.setdefault("completed",[])
        if len(arr)==len(day["tasks"]):
            if day_num not in comp: comp.append(day_num)
        else:
            if day_num in comp: comp.remove(day_num)
        save(self.st); self.render()

    def reset(self):
        self.st={"completed":[],"tasks":{}}; save(self.st); self.render()

    def render(self):
        for w in self.canvas.winfo_children(): w.destroy()
        idx = self.today_idx()
        done_n = len(self.st.get("completed",[]))

        # Header
        hdr = tk.Frame(self.canvas, bg=BG, padx=12, pady=10)
        hdr.pack(fill="x")
        for ev in ("<Button-1>","<B1-Motion>"):
            hdr.bind("<Button-1>", self.drag_start)
            hdr.bind("<B1-Motion>", self.drag_move)

        label = f"DAY {ALL_DAYS[idx]['day']:02d} / 30" if idx is not None else "COMPLETE ✓"
        lbl = tk.Label(hdr, text=label, font=("Consolas",9,"bold"), fg=WHITE, bg=BG)
        lbl.pack(side="left")
        lbl.bind("<Button-1>", self.drag_start); lbl.bind("<B1-Motion>", self.drag_move)
        hdr.bind("<Button-1>", self.drag_start); hdr.bind("<B1-Motion>", self.drag_move)

        x_btn = tk.Label(hdr, text="✕", font=("Segoe UI",10), fg=DIM, bg=BG, cursor="hand2")
        x_btn.pack(side="right")
        x_btn.bind("<Button-1>", lambda e: self.root.destroy())

        # Progress bar
        bar = tk.Canvas(self.canvas, height=1, bg=BORDER, bd=0,
                        highlightthickness=0, width=W-2)
        bar.pack(fill="x", padx=0)
        pct = done_n/31
        bar.create_rectangle(0,0,int((W-2)*pct),1,fill=WHITE,outline="")

        # Spacer
        tk.Frame(self.canvas, bg=BG, height=6).pack(fill="x")

        if idx is None:
            tk.Label(self.canvas, text="All 30 days done! 🎉",
                     font=("Segoe UI",11,"bold"), fg=WHITE, bg=BG,
                     padx=12).pack(anchor="w", pady=6)
            r=tk.Label(self.canvas,text="↺ Reset",font=("Consolas",8,"underline"),
                       fg=GREY,bg=BG,cursor="hand2",padx=12)
            r.pack(anchor="w",pady=(0,10))
            r.bind("<Button-1>",lambda e:self.reset())
        else:
            day = ALL_DAYS[idx]
            tk.Label(self.canvas,
                     text=f"{day['date'].upper()}  ·  {day['week'].upper()}",
                     font=("Consolas",7), fg=DIM, bg=BG,
                     padx=12).pack(anchor="w")
            tk.Label(self.canvas, text=day["title"],
                     font=("Segoe UI",12,"bold"), fg=WHITE, bg=BG,
                     padx=12, wraplength=W-24, justify="left").pack(anchor="w",pady=(3,8))

            checked = self.st.get("tasks",{}).get(str(day["day"]),[])
            for ti, task in enumerate(day["tasks"]):
                is_done = ti in checked
                row = tk.Frame(self.canvas, bg=CARD, pady=8, padx=10, cursor="hand2")
                row.pack(fill="x", padx=8, pady=(0,4))

                box = tk.Label(row, text="▪" if is_done else "▫",
                               font=("Segoe UI",11), fg=WHITE if is_done else GREY, bg=CARD)
                box.pack(side="left", anchor="nw")

                inner = tk.Frame(row, bg=CARD)
                inner.pack(side="left", fill="x", expand=True, padx=(6,0))

                tag = tk.Label(inner, text=task["label"],
                               font=("Consolas",7,"bold"),
                               fg=DIM if is_done else "#555", bg=CARD)
                tag.pack(anchor="w")

                body_f = ("Segoe UI",9,"overstrike") if is_done else ("Segoe UI",9)
                body = tk.Label(inner, text=task["text"],
                                font=body_f, fg=DIM if is_done else GREY,
                                bg=CARD, wraplength=W-80, justify="left", anchor="w")
                body.pack(anchor="w")

                for w in (row,box,inner,tag,body):
                    w.bind("<Button-1>", lambda e,d=day["day"],i=ti: self.toggle(d,i))

        tk.Frame(self.canvas, bg=BG, height=4).pack(fill="x")

        # Resize window to fit content
        self.canvas.update_idletasks()
        h = self.canvas.winfo_reqheight() + 2
        x = self.root.winfo_x(); y = self.root.winfo_y()
        self.root.geometry(f"{W}x{h}+{x}+{y}")

App()
