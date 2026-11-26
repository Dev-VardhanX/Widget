import json, os, sys, tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from win_utils import enable_efficiency_mode, ensure_single_instance, pin_to_desktop, set_dpi_aware

set_dpi_aware()
enable_efficiency_mode()

STATE = r"d:\widget\progress.json"
W     = 380   # wide rectangle

DAYS = [
    {"day":0,"title":"Widget Test","tasks":[
        {"label":"TEST","text":"Click me — widget is live and working"},
        {"label":"SETUP","text":"Tick both tasks to unlock Day 1"}]},
    {"day":1,"title":"Classes & Objects","tasks":[
        {"label":"DSA","text":"Two Sum (1), Contains Duplicate (217)"},
        {"label":"LEARN","text":"Classes, objects, constructors, encapsulation"},
        {"label":"BUILD","text":"Student class + console menu"}]},
    {"day":2,"title":"Inheritance","tasks":[
        {"label":"DSA","text":"Valid Anagram (242), Best Time to Buy Stock (121)"},
        {"label":"LEARN","text":"Inheritance, polymorphism, abstract vs interface"}]},
    {"day":3,"title":"Collections","tasks":[
        {"label":"DSA","text":"Valid Palindrome (125), Reverse String (344)"},
        {"label":"LEARN","text":"ArrayList, HashMap, HashSet"}]},
    {"day":4,"title":"Exceptions","tasks":[
        {"label":"DSA","text":"Single Number (136), Missing Number (268)"},
        {"label":"LEARN","text":"try/catch, custom exceptions, validation"}]},
    {"day":5,"title":"Build: Library Manager","tasks":[
        {"label":"DSA","text":"Majority Element (169), Move Zeroes (283)"},
        {"label":"BUILD","text":"Console library manager with ArrayList + HashMap"}]},
    {"day":6,"title":"Light Review","tasks":[
        {"label":"DSA","text":"Redo 2 hardest problems, no notes"},
        {"label":"REVIEW","text":"Explain library manager code aloud"}]},
    {"day":7,"title":"Streams + Checkpoint","tasks":[
        {"label":"DSA","text":"Intersection Arrays (349), Group Anagrams (49)"},
        {"label":"LEARN","text":"Lambdas, streams: filter, map, collect"},
        {"label":"CHECK","text":"Redo 3 hardest problems from this week"}]},
    {"day":8,"title":"Install Postgres","tasks":[
        {"label":"DSA","text":"Squares of Sorted Array (977), Two Sum II (167)"},
        {"label":"LEARN","text":"Install Postgres, create 3 tables"}]},
    {"day":9,"title":"Basic SQL","tasks":[
        {"label":"DSA","text":"Merge Sorted Array (88), Remove Duplicates (26)"},
        {"label":"LEARN","text":"INSERT SELECT WHERE ORDER BY. 20 rows, 10 queries"}]},
    {"day":10,"title":"Joins","tasks":[
        {"label":"DSA","text":"Max Avg Subarray (643), Longest No-Repeat (3)"},
        {"label":"LEARN","text":"Foreign keys, inner join, left join"}]},
    {"day":11,"title":"Aggregates + Indexes","tasks":[
        {"label":"DSA","text":"Min Size Subarray Sum (209), Longest Common Prefix (14)"},
        {"label":"LEARN","text":"GROUP BY, COUNT, AVG, HAVING, indexes"}]},
    {"day":12,"title":"HTTP & REST","tasks":[
        {"label":"DSA","text":"Subarray Sum K (560), Product Except Self (238)"},
        {"label":"LEARN","text":"HTTP, methods, status codes, JSON. Call a public API"}]},
    {"day":13,"title":"Light Review","tasks":[
        {"label":"DSA","text":"Redo 2 hardest problems"},
        {"label":"REVIEW","text":"Reread SQL and HTTP notes"}]},
    {"day":14,"title":"SQL Checkpoint","tasks":[
        {"label":"DSA","text":"Isomorphic Strings (205), Ransom Note (383)"},
        {"label":"CHECK","text":"10 SQL queries from scratch (2 joins + 1 GROUP BY)"}]},
    {"day":15,"title":"Spring Boot Setup","tasks":[
        {"label":"DSA","text":"Valid Parentheses (20), Min Stack (155)"},
        {"label":"LEARN","text":"Generate at start.spring.io, study folder structure"}]},
    {"day":16,"title":"First Controller","tasks":[
        {"label":"DSA","text":"Queue via Stacks (232), Daily Temperatures (739)"},
        {"label":"LEARN","text":"@RestController, @GetMapping, path vars, params"}]},
    {"day":17,"title":"POST & JSON","tasks":[
        {"label":"DSA","text":"Reverse Linked List (206), Middle of List (876)"},
        {"label":"LEARN","text":"@RequestBody, DTOs, ResponseEntity & status codes"}]},
    {"day":18,"title":"Service Layer","tasks":[
        {"label":"DSA","text":"Merge Two Sorted Lists (21), Linked List Cycle (141)"},
        {"label":"LEARN","text":"@Service, constructor injection, beans"}]},
    {"day":19,"title":"Build: Tasks API","tasks":[
        {"label":"DSA","text":"Palindrome List (234), Remove Nth Node (19)"},
        {"label":"BUILD","text":"In-memory Tasks API (get/create/delete + 404)"}]},
    {"day":20,"title":"Light Review","tasks":[
        {"label":"DSA","text":"Redo 2 hardest problems"},
        {"label":"REVIEW","text":"Read Tasks API and explain every line"}]},
    {"day":21,"title":"Spring Checkpoint","tasks":[
        {"label":"DSA","text":"Remove Dups List (83), Intersect Lists (160)"},
        {"label":"CHECK","text":"Delete an endpoint and rewrite from memory"}]},
    {"day":22,"title":"Connect Postgres","tasks":[
        {"label":"DSA","text":"Binary Search (704), Search Insert Position (35)"},
        {"label":"LEARN","text":"JPA @Entity @Id @GeneratedValue, application.properties"}]},
    {"day":23,"title":"Repositories","tasks":[
        {"label":"DSA","text":"First Bad Version (278), Sqrt(x) (69)"},
        {"label":"LEARN","text":"JpaRepository: save, findAll, findById"}]},
    {"day":24,"title":"Full CRUD","tasks":[
        {"label":"DSA","text":"Find Min Rotated (153), Search Rotated (33)"},
        {"label":"LEARN","text":"Create, read all/one, update (PUT), delete + status codes"}]},
    {"day":25,"title":"Validation & Errors","tasks":[
        {"label":"DSA","text":"Fibonacci (509), Climbing Stairs (70)"},
        {"label":"LEARN","text":"@NotBlank @Size @RestControllerAdvice global handler"}]},
    {"day":26,"title":"Extend the API","tasks":[
        {"label":"DSA","text":"Power of Two (231), Pow(x,n) (50)"},
        {"label":"BUILD","text":"Search notes by title OR add Category one-to-many"}]},
    {"day":27,"title":"Light Review","tasks":[
        {"label":"DSA","text":"Redo 2 hardest problems"},
        {"label":"REVIEW","text":"Draft README: what it does, how to run, endpoints"}]},
    {"day":28,"title":"Push to GitHub","tasks":[
        {"label":"DSA","text":"Max Depth of Tree (104), Invert Binary Tree (226)"},
        {"label":"CHECK","text":"Push with README, clone to new folder and verify"}]},
    {"day":29,"title":"Explain Your Code","tasks":[
        {"label":"DSA","text":"Redo 2 problems you failed earlier"},
        {"label":"REVIEW","text":"Read notes API top to bottom, explain every file aloud"}]},
    {"day":30,"title":"Count & Plan","tasks":[
        {"label":"DSA","text":"One problem, no hints"},
        {"label":"REVIEW","text":"Count solved, list 3 weak topics, plan Month 2"}]},
]

BG   = "#0a0a0a"
CARD = "#111111"
SEP  = "#1e1e1e"
WHT  = "#eeeeee"
MID  = "#606060"
DIM  = "#2a2a2a"
ACC  = "#ffffff"

def load():
    try:
        with open(STATE, encoding="utf-8") as f: return json.load(f)
    except: return {"completed": [], "tasks": {}}

def save(st):
    with open(STATE, "w", encoding="utf-8") as f: json.dump(st, f, indent=2)

class Widget:
    def __init__(self):
        if not ensure_single_instance("Planner"):
            return
        self.st = load()
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.configure(bg=SEP)

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = self.st.get("x", sw - W - 16)
        y = self.st.get("y", sh - 300 - 48)
        self.root.geometry(f"{W}x200+{int(x)}+{int(y)}")

        self.body = tk.Frame(self.root, bg=BG)
        self.body.pack(fill="both", expand=True, padx=1, pady=1)

        self._ox = self._oy = 0
        self.draw()

        self.root.update()
        pin_to_desktop(int(self.root.frame(), 16))
        self.root.mainloop()

    def _bd(self, w):
        def ds(e): self._ox = e.x_root - self.root.winfo_x(); self._oy = e.y_root - self.root.winfo_y()
        def dm(e):
            nx, ny = e.x_root - self._ox, e.y_root - self._oy
            self.root.geometry(f"+{nx}+{ny}")
            self.st["x"], self.st["y"] = nx, ny
        def dr(_e): save(self.st)
        w.bind("<Button-1>", ds); w.bind("<B1-Motion>", dm); w.bind("<ButtonRelease-1>", dr)

    def _idx(self):
        done = set(self.st.get("completed", []))
        for i, d in enumerate(DAYS):
            if d["day"] not in done: return i
        return None

    def _toggle(self, day_num, ti):
        k   = str(day_num)
        arr = self.st.setdefault("tasks", {}).setdefault(k, [])
        if ti in arr: arr.remove(ti)
        else: arr.append(ti)
        day  = next(d for d in DAYS if d["day"] == day_num)
        comp = self.st.setdefault("completed", [])
        if len(arr) == len(day["tasks"]):
            if day_num not in comp: comp.append(day_num)
        else:
            if day_num in comp: comp.remove(day_num)
        save(self.st); self.draw()

    def draw(self):
        for w in self.body.winfo_children(): w.destroy()

        idx    = self._idx()
        done_n = len(self.st.get("completed", []))

        # ── Header ───────────────────────────────────────
        hdr = tk.Frame(self.body, bg=BG, padx=14, pady=10)
        hdr.pack(fill="x")
        self._bd(hdr)

        day_no = DAYS[idx]["day"] if idx is not None else 30
        num = tk.Label(hdr, text=f"{day_no:02d}",
                       font=("Segoe UI", 22, "bold"), fg=WHT, bg=BG)
        num.pack(side="left")
        self._bd(num)

        of30 = tk.Label(hdr, text="/ 30",
                        font=("Segoe UI", 9), fg=MID, bg=BG)
        of30.pack(side="left", padx=(5,0), anchor="s", pady=(0,4))
        self._bd(of30)

        close = tk.Label(hdr, text="×", font=("Segoe UI", 13), fg=DIM, bg=BG, cursor="hand2")
        close.pack(side="right", anchor="n")
        close.bind("<Button-1>", lambda e: self.root.destroy())

        # ── Progress bar ─────────────────────────────────
        bar = tk.Frame(self.body, bg=SEP, height=1)
        bar.pack(fill="x", padx=14, pady=(0, 10))
        pct = done_n / 31
        if pct > 0:
            tk.Frame(bar, bg=ACC, height=1,
                     width=int((W - 30) * pct)).place(x=0, y=0)

        # ── All done ─────────────────────────────────────
        if idx is None:
            tk.Label(self.body, text="All 30 days completed  ✓",
                     font=("Segoe UI", 12, "bold"), fg=ACC, bg=BG,
                     padx=14).pack(anchor="w", pady=(6,4))
            r = tk.Label(self.body, text="reset", font=("Segoe UI", 9, "underline"),
                         fg=MID, bg=BG, padx=14, cursor="hand2")
            r.pack(anchor="w", pady=(0,12))
            r.bind("<Button-1>", lambda e: (self.st.update({"completed":[],"tasks":{}}),
                                             save(self.st), self.draw()))
            self._fit(); return

        day = DAYS[idx]

        # ── Title ─────────────────────────────────────────
        tk.Label(self.body, text=day["title"],
                 font=("Segoe UI", 12, "bold"), fg=WHT, bg=BG,
                 padx=14, anchor="w",
                 wraplength=W - 28, justify="left").pack(fill="x", pady=(0, 8))

        # ── Divider ───────────────────────────────────────
        tk.Frame(self.body, bg=SEP, height=1).pack(fill="x", padx=14, pady=(0, 6))

        # ── Task rows ─────────────────────────────────────
        checked = self.st.get("tasks", {}).get(str(day["day"]), [])
        for ti, task in enumerate(day["tasks"]):
            done_t = ti in checked
            row = tk.Frame(self.body, bg=CARD, padx=10, pady=8, cursor="hand2")
            row.pack(fill="x", padx=14, pady=(0, 4))

            dot = tk.Label(row, text="●" if done_t else "○",
                           font=("Segoe UI", 9),
                           fg=ACC if done_t else DIM, bg=CARD)
            dot.pack(side="left", anchor="nw", padx=(0, 10), pady=(1,0))

            col = tk.Frame(row, bg=CARD)
            col.pack(side="left", fill="x", expand=True)

            tk.Label(col, text=task["label"],
                     font=("Segoe UI", 7, "bold"),
                     fg=MID if not done_t else DIM, bg=CARD,
                     anchor="w").pack(fill="x")

            tk.Label(col, text=task["text"],
                     font=("Segoe UI", 9, "overstrike" if done_t else "normal"),
                     fg=DIM if done_t else MID, bg=CARD,
                     wraplength=W - 80, justify="left", anchor="w").pack(fill="x")

            cb = lambda e, d=day["day"], i=ti: self._toggle(d, i)
            for widget in [row, dot, col] + list(col.winfo_children()):
                widget.bind("<Button-1>", cb)

        tk.Frame(self.body, bg=BG, height=6).pack(fill="x")
        self._fit()

    def _fit(self):
        self.body.update_idletasks()
        h = self.body.winfo_reqheight() + 2
        x, y = self.root.winfo_x(), self.root.winfo_y()
        self.root.geometry(f"{W}x{h}+{x}+{y}")

Widget()
