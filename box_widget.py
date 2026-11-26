import json
import os
import shutil
import sys
import tkinter as tk
from tkinter import filedialog

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from win_utils import enable_efficiency_mode, ensure_single_instance, pin_to_desktop, set_dpi_aware

set_dpi_aware()
enable_efficiency_mode()

# Strict Black & White Palette (matches go.py)
BG = "#0a0a0a"
CARD = "#111111"
CARD_HOVER = "#1b1b1b"
SEP = "#1e1e1e"
WHT = "#eeeeee"
MID = "#777777"
DIM = "#333333"
ACC = "#ffffff"

BOX_W = 200
SUPPORTED_EXTS = (".lnk", ".url", ".exe", ".bat")


def _load_state(state_file):
    try:
        with open(state_file, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_state(state_file, state):
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def scan_items(folder_path):
    """Scan a widget subfolder for supported shortcuts and executables."""
    os.makedirs(folder_path, exist_ok=True)
    items = []
    for name in sorted(os.listdir(folder_path), key=str.lower):
        if name.lower().endswith(SUPPORTED_EXTS):
            display = os.path.splitext(name)[0].replace("®", "").replace("™", "").strip()
            items.append({"name": display, "path": os.path.join(folder_path, name)})
    return items


class BoxWidget:
    """Reusable minimalist black-and-white collapsible desktop launcher box."""

    def __init__(self, title, folder_name, state_filename, default_y=40):
        if not ensure_single_instance(f"Box_{folder_name}"):
            return
        self.title = title
        self.items_dir = os.path.join(BASE_DIR, folder_name)
        self.state_file = os.path.join(BASE_DIR, state_filename)
        self.state = _load_state(self.state_file)
        self.expanded = False
        self.items = scan_items(self.items_dir)

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.configure(bg=SEP)

        sw = self.root.winfo_screenwidth()
        x = self.state.get("x", sw - BOX_W - 16)
        y = self.state.get("y", default_y)
        self.root.geometry(f"{BOX_W}x44+{int(x)}+{int(y)}")

        self.body = tk.Frame(self.root, bg=BG)
        self.body.pack(fill="both", expand=True, padx=1, pady=1)

        self._drag_ox = 0
        self._drag_oy = 0
        self._dragged = False

        self.draw()

        self.root.update()
        pin_to_desktop(int(self.root.frame(), 16))
        self.root.mainloop()

    def _on_press(self, event):
        self._drag_ox = event.x_root - self.root.winfo_x()
        self._drag_oy = event.y_root - self.root.winfo_y()
        self._dragged = False

    def _on_motion(self, event):
        self._dragged = True
        nx = event.x_root - self._drag_ox
        ny = event.y_root - self._drag_oy
        self.root.geometry(f"+{nx}+{ny}")
        self.state["x"] = nx
        self.state["y"] = ny

    def _on_release(self, _event):
        if self._dragged:
            _save_state(self.state_file, self.state)
        else:
            self.toggle_expand()

    def _bind_header_interaction(self, widget):
        widget.bind("<ButtonPress-1>", self._on_press)
        widget.bind("<B1-Motion>", self._on_motion)
        widget.bind("<ButtonRelease-1>", self._on_release)

    def toggle_expand(self):
        self.expanded = not self.expanded
        if self.expanded:
            self.items = scan_items(self.items_dir)
        self.draw()

    def launch_item(self, path):
        try:
            os.startfile(path)
        except Exception:
            pass
        self.expanded = False
        self.draw()

    def add_item(self):
        file_path = filedialog.askopenfilename(
            title=f"Add App to {self.title}",
            filetypes=[
                ("Apps & Shortcuts", "*.lnk;*.url;*.exe;*.bat"),
                ("All Files", "*.*"),
            ],
        )
        if not file_path:
            return
        os.makedirs(self.items_dir, exist_ok=True)
        dest = os.path.join(self.items_dir, os.path.basename(file_path))
        try:
            if os.path.abspath(file_path) != os.path.abspath(dest):
                shutil.copy2(file_path, dest)
        except Exception:
            pass
        self.items = scan_items(self.items_dir)
        self.draw()

    def draw(self):
        for w in self.body.winfo_children():
            w.destroy()

        hdr = tk.Frame(self.body, bg=BG, padx=12, pady=10, cursor="hand2")
        hdr.pack(fill="x")
        self._bind_header_interaction(hdr)

        title = tk.Label(
            hdr,
            text=self.title,
            font=("Segoe UI", 9, "bold"),
            fg=WHT,
            bg=BG,
        )
        title.pack(side="left")
        self._bind_header_interaction(title)

        close_btn = tk.Label(
            hdr,
            text="×",
            font=("Segoe UI", 11),
            fg=DIM,
            bg=BG,
            cursor="hand2",
        )
        close_btn.pack(side="right", padx=(6, 0))
        close_btn.bind("<Button-1>", lambda e: self.root.destroy())
        close_btn.bind("<Enter>", lambda e: close_btn.configure(fg=WHT))
        close_btn.bind("<Leave>", lambda e: close_btn.configure(fg=DIM))

        arrow = tk.Label(
            hdr,
            text=f"{len(self.items)}  {'▴' if self.expanded else '▾'}",
            font=("Segoe UI", 8),
            fg=MID,
            bg=BG,
        )
        arrow.pack(side="right")
        self._bind_header_interaction(arrow)

        if self.expanded:
            tk.Frame(self.body, bg=SEP, height=1).pack(fill="x", padx=10, pady=(0, 6))

            if not self.items:
                tk.Label(
                    self.body,
                    text="Empty folder",
                    font=("Segoe UI", 8),
                    fg=MID,
                    bg=BG,
                    padx=12,
                    pady=6,
                    anchor="w",
                ).pack(fill="x")
            else:
                for item in self.items:
                    self._item_row(item)

            ftr = tk.Frame(self.body, bg=BG, padx=12, pady=6)
            ftr.pack(fill="x")

            add_lbl = tk.Label(
                ftr,
                text="+ add",
                font=("Segoe UI", 8),
                fg=MID,
                bg=BG,
                cursor="hand2",
            )
            add_lbl.pack(side="left")
            add_lbl.bind("<Button-1>", lambda e: self.add_item())
            add_lbl.bind("<Enter>", lambda e: add_lbl.configure(fg=WHT))
            add_lbl.bind("<Leave>", lambda e: add_lbl.configure(fg=MID))

            dir_lbl = tk.Label(
                ftr,
                text="folder",
                font=("Segoe UI", 8),
                fg=DIM,
                bg=BG,
                cursor="hand2",
            )
            dir_lbl.pack(side="right")
            dir_lbl.bind("<Button-1>", lambda e: os.startfile(self.items_dir))
            dir_lbl.bind("<Enter>", lambda e: dir_lbl.configure(fg=WHT))
            dir_lbl.bind("<Leave>", lambda e: dir_lbl.configure(fg=DIM))

        self.body.update_idletasks()
        h = self.body.winfo_reqheight() + 2
        x = self.root.winfo_x()
        y = self.root.winfo_y()
        self.root.geometry(f"{BOX_W}x{h}+{x}+{y}")

    def _item_row(self, item):
        row = tk.Frame(self.body, bg=CARD, padx=10, pady=7, cursor="hand2")
        row.pack(fill="x", padx=10, pady=(0, 3))

        marker = tk.Label(
            row,
            text="▸",
            font=("Segoe UI", 8),
            fg=MID,
            bg=CARD,
        )
        marker.pack(side="left", padx=(0, 7))

        name_lbl = tk.Label(
            row,
            text=item["name"],
            font=("Segoe UI", 9),
            fg=WHT,
            bg=CARD,
            anchor="w",
        )
        name_lbl.pack(side="left", fill="x", expand=True)

        def on_enter(_):
            row.configure(bg=CARD_HOVER)
            marker.configure(bg=CARD_HOVER, fg=ACC)
            name_lbl.configure(bg=CARD_HOVER, fg=ACC)

        def on_leave(_):
            row.configure(bg=CARD)
            marker.configure(bg=CARD, fg=MID)
            name_lbl.configure(bg=CARD, fg=WHT)

        def on_click(_):
            self.launch_item(item["path"])

        for w in (row, marker, name_lbl):
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", on_click)
