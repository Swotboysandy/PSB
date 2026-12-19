"""Draggable storage and quota bar for Windows and macOS."""

import json
import math
import os
from datetime import datetime
from pathlib import Path
import queue
import random
import shutil
import subprocess
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont

ROOT = Path(__file__).resolve().parent
SETTINGS = Path.home() / ".config" / "portable-status-bar.json"
WINDOWS = sys.platform == "win32"
FLAGS = subprocess.CREATE_NO_WINDOW if WINDOWS else 0
BG, TILE, TEXT, MUTED = "#111318", "#17212d", "#eef2f8", "#a7b2c1"
TILE_EDGE = "#34465a"
TRANSPARENCY_KEY = "#010203"
EDGE_INSET = 8
TOP_INSET = 28 if sys.platform == "darwin" else EDGE_INSET
BOTTOM_INSET = 56


def nearest_corner(x, y, width, height, screen_width, screen_height):
    side = "left" if x + width / 2 < screen_width / 2 else "right"
    edge = "top" if y + height / 2 < screen_height / 2 else "bottom"
    return f"{edge}-{side}"


def corner_position(corner, width, height, screen_width, screen_height):
    edge, side = corner.split("-")
    x = EDGE_INSET if side == "left" else screen_width - width - EDGE_INSET
    y = TOP_INSET if edge == "top" else screen_height - height - BOTTOM_INSET
    return x, y


def read_settings():
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def quota_color(percent):
    if percent <= 15:
        return "#ff8c9a"
    if percent <= 45:
        return "#ffbb78"
    return "#8cc8ff"


def iso_timestamp(value):
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed.timestamp() if parsed.tzinfo is not None else None
    except (AttributeError, ValueError, OverflowError):
        return None


CLAUDE_CACHE = SETTINGS.with_name("psb-claude-quota.json")


def _claude_desktop_history():
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Claude-Data"
    candidates = sorted(
        base.glob("claude_*/plan-usage-history.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    ) if base.is_dir() else []
    if not candidates:
        return []
    data = json.loads(candidates[0].read_text(encoding="utf-8"))
    samples = data.get("samples")
    if not isinstance(samples, list) or not samples:
        return []
    latest = samples[-1]
    if not isinstance(latest, dict):
        return []
    sample_ts = latest.get("t")
    usage = latest.get("u")
    if not isinstance(sample_ts, (int, float)) or not isinstance(usage, dict):
        return []
    age = time.time() - sample_ts / 1000.0
    rows = []
    for key, label, span in (("fh", "5h", 18000), ("sd", "7d", 604800)):
        used = usage.get(key)
        if type(used) in (int, float) and 0 <= used <= 100 and 0 <= age < span:
            rows.append((label, 100 - used, None, span))
    return rows


def claude():
    rows = []
    try:
        snapshot = json.loads(CLAUDE_CACHE.read_text(encoding="utf-8"))
        now = time.time()
        for key, label, span in (("five_hour", "5h", 18000), ("seven_day", "7d", 604800)):
            window = snapshot.get(key)
            if not isinstance(window, dict):
                continue
            used, reset = window.get("used_percentage"), window.get("resets_at")
            if (type(used) in (int, float) and 0 <= used <= 100
                    and type(reset) in (int, float) and now < reset <= now + span + 3600):
                rows.append((label, 100 - used, reset, span))
    except (OSError, ValueError, KeyError, TypeError):
        pass
    if rows:
        return rows
    return _claude_desktop_history()


def countdown(reset, now):
    if not isinstance(reset, (int, float)) or not math.isfinite(reset):
        return "reset time unavailable"
    seconds = reset - now
    if seconds <= 0:
        return "reset due"
    if seconds < 60:
        return "reset in <1m"
    days, minutes = divmod(int(seconds // 60), 1440)
    hours, minutes = divmod(minutes, 60)
    if days:
        return f"reset in {days}d {hours}h"
    if hours:
        return f"reset in {hours}h {minutes}m"
    return f"reset in {minutes}m"


def time_fraction(reset, duration, now):
    if not isinstance(reset, (int, float)) or not math.isfinite(reset):
        return None
    return max(0, min(1, (reset - now) / duration))


def cli(name):
    if WINDOWS and name == "agy":
        installed = Path.home() / ".config/yasb/quota-tools/agy.exe"
        if installed.is_file():
            return str(installed)
    if WINDOWS and name == "codex":
        npm = Path(os.environ.get("APPDATA", "")) / "npm" / "node_modules/@openai/codex"
        roots = [npm, Path(r"C:\nvm4w\nodejs\node_modules\@openai\codex")]
        for root in roots:
            path = next(root.rglob("codex.exe"), None)
            if path:
                return str(path)
    return shutil.which(name)


def antigravity():
    exe = cli("agy")
    if not exe:
        return []
    result = subprocess.run(
        [exe, "usage", "--json"], capture_output=True, encoding="utf-8",
        stdin=subprocess.DEVNULL, timeout=25, check=True, creationflags=FLAGS,
    )
    groups = json.loads(result.stdout)["command"]["data"]["groups"]
    group = next((g for g in groups if "gemini" in g["name"].lower()), None)
    if not group:
        return []
    buckets = {b["window"]: b for b in group["buckets"]}
    return [(label, 100 * buckets[key]["remaining_fraction"],
             iso_timestamp(buckets[key].get("reset_time")), duration)
            for key, label, duration in (("5h", "5h", 18000), ("weekly", "7d", 604800))
            if key in buckets and isinstance(buckets[key].get("remaining_fraction"), (int, float))]


def codex():
    exe = cli("codex")
    if not exe:
        return []
    messages = queue.Queue()
    with subprocess.Popen(
        [exe, "app-server", "--listen", "stdio://"], stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8",
        creationflags=FLAGS,
    ) as process:
        def collect():
            for line in process.stdout:
                messages.put(line)
            messages.put(None)

        threading.Thread(target=collect, daemon=True).start()

        def send(method, **fields):
            process.stdin.write(json.dumps({"method": method, **fields}) + "\n")
            process.stdin.flush()

        def receive(request_id):
            deadline = time.monotonic() + 12
            while True:
                line = messages.get(timeout=max(0, deadline - time.monotonic()))
                if line is None:
                    return {}
                try:
                    response = json.loads(line)
                except ValueError:
                    continue
                if response.get("id") == request_id:
                    return response.get("result", {})

        try:
            send("initialize", id=1, params={"clientInfo": {"name": "desktop-status-bar", "version": "1.0"}})
            if not receive(1):
                return []
            send("initialized")
            send("account/rateLimits/read", id=2)
            limits = receive(2).get("rateLimits", {})
            return [(label, 100 - bucket["usedPercent"], bucket.get("resetsAt"),
                     60 * (bucket.get("windowDurationMins") or minutes))
                    for key, label, minutes in (("primary", "5h", 300), ("secondary", "7d", 10080))
                    if (bucket := limits.get(key)) and isinstance(bucket.get("usedPercent"), (int, float))]
        finally:
            process.terminate()


def drives():
    if WINDOWS:
        return [(name, name + "\\") for name in ("C:", "F:")]
    volumes = Path("/Volumes")
    return [("Mac", "/")] + [(p.name, p) for p in sorted(volumes.iterdir()) if p.is_mount()]


class Bar:
    def __init__(self, root):
        self.root = root
        self.settings = read_settings()
        self.mode = self.settings.get("layout", "stacked")
        self.zoom = int(self.settings.get("zoom", 100))
        self.corner = self.settings.get("corner", "bottom-right")
        self.free_pos = bool(self.settings.get("free_pos", False))
        self.pos_x = self.settings.get("x")
        self.pos_y = self.settings.get("y")
        self.motion_samples = []
        self.last_flee = 0.0
        self.provider_data = {}
        self.inbox = queue.Queue()
        self.icons = {}
        self.drag_start = None
        self.clock_tip = None
        families = set(tkfont.families(root))
        self.font = "Montserrat" if "Montserrat" in families else "TkDefaultFont"
        root.title("Portable Status Bar")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        self.background = BG
        if WINDOWS:
            root.attributes("-transparentcolor", TRANSPARENCY_KEY)
            self.background = TRANSPARENCY_KEY
        elif sys.platform == "darwin" and root.tk.call("tk", "windowingsystem") == "aqua":
            try:
                root.attributes("-transparent", True)
                self.background = "systemTransparent"
            except tk.TclError:
                pass
        root.configure(bg=self.background)
        root.bind("<Escape>", lambda event: root.destroy())
        self.draw()
        root.update_idletasks()
        if "corner" not in self.settings and "x" in self.settings and "y" in self.settings:
            self.corner = nearest_corner(self.settings["x"], self.settings["y"],
                                         root.winfo_reqwidth(), root.winfo_reqheight(),
                                         root.winfo_screenwidth(), root.winfo_screenheight())
            self.draw()
            root.update_idletasks()
        self.dock()
        root.after(150, self.receive)
        self.antigravity_failures = 0
        root.after(300, self.refresh_quota, "Codex", codex)
        root.after(300, self.refresh_quota, "Claude", claude)
        root.after(300, self.refresh_quota, "Antigravity", antigravity)
        root.after(60000, self.refresh_drives)
        root.after(15000, self.refresh_clocks)

    def place(self, x, y):
        x = max(0, min(x, self.root.winfo_screenwidth() - self.root.winfo_reqwidth()))
        y = max(TOP_INSET, min(y, self.root.winfo_screenheight() - self.root.winfo_reqheight() - BOTTOM_INSET))
        self.pos_x, self.pos_y = int(x), int(y)
        self.root.geometry(f"+{self.pos_x}+{self.pos_y}")

    def dock(self):
        root = self.root
        if self.free_pos and isinstance(self.pos_x, (int, float)) and isinstance(self.pos_y, (int, float)):
            self.place(int(self.pos_x), int(self.pos_y))
            return
        self.place(*corner_position(self.corner, root.winfo_reqwidth(), root.winfo_reqheight(),
                                    root.winfo_screenwidth(), root.winfo_screenheight()))

    def save(self):
        self.settings.update(
            corner=self.corner,
            layout=self.mode,
            zoom=self.zoom,
            free_pos=self.free_pos,
            x=self.pos_x,
            y=self.pos_y,
        )
        SETTINGS.parent.mkdir(parents=True, exist_ok=True)
        temporary = SETTINGS.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.settings), encoding="utf-8")
        temporary.replace(SETTINGS)

    def bind_drag(self, target):
        target.bind("<ButtonPress-1>", self.pickup)
        target.bind("<B1-Motion>", self.drag)
        target.bind("<ButtonRelease-1>", self.drop)
        target.bind("<Motion>", self.on_hover_motion, add="+")

    def on_hover_motion(self, event):
        if self.drag_start:
            return
        now = time.monotonic()
        if now - self.last_flee < 1.0:
            return
        self.motion_samples.append((now, event.x_root, event.y_root))
        cutoff = now - 0.45
        self.motion_samples = [s for s in self.motion_samples if s[0] >= cutoff]
        if len(self.motion_samples) < 5:
            return
        distance = 0.0
        reversals = 0
        prev_dx = 0
        prev_dy = 0
        for (_, x0, y0), (_, x1, y1) in zip(self.motion_samples, self.motion_samples[1:]):
            dx, dy = x1 - x0, y1 - y0
            distance += math.hypot(dx, dy)
            if abs(dx) >= 6:
                if prev_dx and (dx > 0) != (prev_dx > 0):
                    reversals += 1
                prev_dx = dx
            if abs(dy) >= 6:
                if prev_dy and (dy > 0) != (prev_dy > 0):
                    reversals += 1
                prev_dy = dy
        if (reversals >= 3 and distance >= 180) or distance >= 450:
            self.motion_samples.clear()
            self.last_flee = now
            self.flee_to_other_corner()

    def flee_to_other_corner(self):
        root = self.root
        root.update_idletasks()
        current = nearest_corner(root.winfo_x(), root.winfo_y(),
                                 root.winfo_reqwidth(), root.winfo_reqheight(),
                                 root.winfo_screenwidth(), root.winfo_screenheight())
        choices = [c for c in ("top-left", "top-right", "bottom-left", "bottom-right") if c != current]
        self.corner = random.choice(choices)
        self.free_pos = False
        self.refresh_layout()
        self.save()

    def pickup(self, event):
        self.motion_samples.clear()
        self.drag_start = (event.x_root - self.root.winfo_x(), event.y_root - self.root.winfo_y())

    def drag(self, event):
        if self.drag_start:
            self.place(event.x_root - self.drag_start[0], event.y_root - self.drag_start[1])

    def drop(self, _event):
        if self.drag_start:
            self.drag_start = None
            root = self.root
            root.update_idletasks()
            self.pos_x, self.pos_y = root.winfo_x(), root.winfo_y()
            self.free_pos = True
            self.corner = nearest_corner(self.pos_x, self.pos_y,
                                         root.winfo_reqwidth(), root.winfo_reqheight(),
                                         root.winfo_screenwidth(), root.winfo_screenheight())
            self.refresh_layout()
            self.save()

    def label(self, parent, text, color=TEXT, image=None):
        widget = tk.Label(parent, text=text, fg=color, bg=TILE, image=image,
                          compound="left", font=(self.font, max(8, round(10 * self.zoom / 100))),
                          cursor="fleur", padx=4, pady=4)
        widget.pack(side="left")
        self.bind_drag(widget)
        return widget

    def surface(self, parent):
        shell = tk.Frame(parent, bg=self.background)
        backdrop = tk.Canvas(shell, bg=self.background, highlightthickness=0, borderwidth=0)
        backdrop.place(x=0, y=0, relwidth=1, relheight=1)
        content = tk.Frame(shell, bg=TILE)
        content.pack(padx=13, pady=4)
        for widget in (shell, backdrop, content):
            self.bind_drag(widget)

        def draw_edge(event):
            x, y = event.width - 1, event.height - 1
            backdrop.delete("surface")
            for inset, color in ((0, TILE_EDGE), (1, TILE)):
                diameter = min(x, y) - 2 * inset
                if diameter < 2:
                    continue
                center = inset + diameter / 2
                right = x - inset
                bottom = y - inset
                backdrop.create_oval(inset, inset, inset + diameter, bottom,
                                     fill=color, outline="", tags="surface")
                backdrop.create_oval(right - diameter, inset, right, bottom,
                                     fill=color, outline="", tags="surface")
                backdrop.create_rectangle(center, inset, x - center, bottom,
                                          fill=color, outline="", tags="surface")

        backdrop.bind("<Configure>", draw_edge)
        return shell, content

    def logo(self, name):
        if name not in self.icons:
            path = ROOT / "icons" / f"{name.lower()}-color.png"
            if path.is_file():
                image = tk.PhotoImage(file=path)
                self.icons[name] = image.subsample(max(1, round(image.width() / 15)))
        return self.icons.get(name)

    def hide_clock_tip(self, _event=None):
        if self.clock_tip:
            self.clock_tip.destroy()
            self.clock_tip = None
            self.clock_tip_key = None

    def show_clock_tip(self, event, key):
        if self.drag_start:
            return
        self.hide_clock_tip()
        _, _, reset, _, _ = self.clocks[key]
        tip = tk.Toplevel(self.root)
        tip.overrideredirect(True)
        tip.attributes("-topmost", True)
        self.clock_tip_label = tk.Label(tip, text=countdown(reset, time.time()),
                                        bg=TILE, fg=TEXT, padx=8, pady=5, font=(self.font, 10))
        self.clock_tip_label.pack()
        tip.update_idletasks()
        width, height = tip.winfo_reqwidth(), tip.winfo_reqheight()
        x = max(0, min(event.x_root - width // 2, self.root.winfo_screenwidth() - width))
        y = event.y_root - height - 16 if event.y_root > height + 16 else event.y_root + 18
        tip.geometry(f"+{x}+{y}")
        self.clock_tip = tip
        self.clock_tip_key = key

    def clock(self, parent, key, quota_label, reset, duration):
        diameter = max(11, round(17 * self.zoom / 100))
        ring = tk.Canvas(parent, width=diameter, height=diameter, bg=TILE,
                         highlightthickness=0, borderwidth=0, cursor="fleur")
        ring.pack(side="left", padx=(4, 0))
        self.bind_drag(ring)
        for widget in (quota_label, ring):
            widget.bind("<Enter>", lambda event: self.show_clock_tip(event, key))
            widget.bind("<Leave>", self.hide_clock_tip)
            widget.bind("<ButtonPress-1>", self.hide_clock_tip, add="+")
        self.clocks[key] = (quota_label, ring, reset, duration, diameter)

    def update_clocks(self):
        now = time.time()
        if self.clock_tip:
            self.clock_tip_label.configure(text=countdown(self.clocks[self.clock_tip_key][2], now))
        for _, ring, reset, duration, diameter in self.clocks.values():
            ring.delete("all")
            edge = diameter - 3
            ring.create_oval(3, 3, edge, edge, outline="#495567", width=1)
            fraction = time_fraction(reset, duration, now)
            if fraction is None:
                continue
            color = "#ffbc83" if fraction <= 0.1 else "#a8c8f0"
            if fraction >= 0.999:
                ring.create_oval(3, 3, edge, edge, outline=color, width=2)
            elif fraction > 0:
                ring.create_arc(3, 3, edge, edge, start=90, extent=-360 * fraction,
                                style="arc", outline=color, width=2)
            center = diameter / 2
            angle = math.tau * fraction
            marker_x = center + (center - 3) * math.sin(angle)
            marker_y = center - (center - 3) * math.cos(angle)
            ring.create_line(center, center, marker_x, marker_y, fill=color, width=1)
            ring.create_oval(marker_x-1.4, marker_y-1.4, marker_x+1.4, marker_y+1.4,
                             fill=color, outline="")

    def refresh_clocks(self):
        self.update_clocks()
        self.root.after(15000, self.refresh_clocks)

    def storage_values(self):
        for name, path in drives():
            try:
                yield name, f"{shutil.disk_usage(path).free / 2**30:.1f} GiB free"
            except OSError:
                yield name, "unavailable"

    def draw_provider(self, name, values):
        tile = self.provider_tiles[name]
        if self.clock_tip and self.clock_tip_key[0] == name:
            self.hide_clock_tip()
        for key in [key for key in self.clocks if key[0] == name]:
            del self.clocks[key]
        for child in tile.winfo_children()[1:]:
            child.destroy()
        if not values:
            self.label(tile, "Unavailable", MUTED)
        for window, percent, reset, duration in values:
            label = self.label(tile, f"{window} {percent:.0f}%", quota_color(percent))
            label.configure(width=len(window) + 5, anchor="w")
            self.clock(tile, (name, window), label, reset, duration)

    def draw(self):
        self.hide_clock_tip()
        for child in self.root.winfo_children():
            child.destroy()
        self.clocks = {}
        self.provider_tiles = {}
        self.drive_labels = {}
        storage = list(self.storage_values())
        quota = [(name, self.provider_data.get(name, [])) for name in ("Codex", "Claude", "Antigravity")]
        items = storage + quota
        rows = [items] if self.mode == "horizontal" else [[item] for item in items] if self.mode == "vertical" else [quota, storage]
        side = "right" if self.corner.endswith("-right") else "left"
        for row in rows:
            line = tk.Frame(self.root, bg=self.background)
            line.pack(fill="x", padx=4, pady=(3, 0))
            self.bind_drag(line)
            group = tk.Frame(line, bg=self.background)
            group.pack(side=side)
            self.bind_drag(group)
            for name, value in row:
                surface, tile = self.surface(group)
                surface.pack(side="left", padx=(0, 3) if side == "left" else (3, 0), pady=1)
                self.label(tile, name, image=self.logo(name))
                if isinstance(value, list):
                    self.provider_tiles[name] = tile
                    self.draw_provider(name, value)
                else:
                    self.drive_labels[name] = self.label(tile, value, MUTED)
        control_row = tk.Frame(self.root, bg=self.background)
        control_row.pack(fill="x", padx=4, pady=4)
        self.bind_drag(control_row)
        surface, controls = self.surface(control_row)
        surface.pack(side=side)
        self.label(controls, "Drag to move", MUTED)
        menu = tk.Menubutton(controls, text="Layout", bg=TILE, fg=TEXT, activebackground=TILE,
                             activeforeground=TEXT, highlightthickness=0, borderwidth=0, padx=6)
        options = tk.Menu(menu, tearoff=False)
        for mode in ("horizontal", "stacked", "vertical"):
            options.add_command(label=mode.title(), command=lambda mode=mode: self.change(mode=mode))
        menu.configure(menu=options)
        menu.pack(side="left")
        for text, action in (("-", lambda: self.change(delta=-10)), ("+", lambda: self.change(delta=10)),
                             ("Close", self.root.destroy)):
            tk.Button(controls, text=text, command=action, bg=TILE, fg=TEXT, relief="flat",
                      activebackground="#334054", activeforeground=TEXT).pack(side="left", padx=2)
        self.update_clocks()

    def change(self, mode=None, delta=0):
        self.mode = mode or self.mode
        self.zoom = max(70, min(150, self.zoom + delta))
        self.refresh_layout()
        self.save()

    def refresh_layout(self):
        self.draw()
        self.root.update_idletasks()
        self.dock()

    def refresh_drives(self):
        if not self.drag_start:
            storage = dict(self.storage_values())
            if storage.keys() != self.drive_labels.keys():
                self.refresh_layout()
            else:
                for name, value in storage.items():
                    label = self.drive_labels[name]
                    if label.cget("text") != value:
                        label.configure(text=value)
                        self.root.after_idle(self.dock)
        self.root.after(60000, self.refresh_drives)

    def refresh_quota(self, name, reader):
        def fetch():
            try:
                data = reader()
            except (OSError, ValueError, KeyError, TypeError, queue.Empty, subprocess.SubprocessError):
                data = []
            self.inbox.put((name, data))

        threading.Thread(target=fetch, daemon=True).start()

    def receive(self):
        if not self.drag_start:
            while not self.inbox.empty():
                name, values = self.inbox.get_nowait()
                if name == "Claude":
                    self.root.after(10000, self.refresh_quota, name, claude)
                    if values != self.provider_data.get(name):
                        self.provider_data[name] = values
                        self.draw_provider(name, values)
                        self.update_clocks()
                        self.root.after_idle(self.dock)
                    continue
                if name == "Antigravity":
                    self.antigravity_failures = 0 if values else self.antigravity_failures + 1
                    retrying = 0 < self.antigravity_failures < 3
                    self.root.after(5000 if retrying else 30000,
                                    self.refresh_quota, name, antigravity)
                else:
                    self.root.after(300000, self.refresh_quota, name, codex)
                previous = self.provider_data.get(name, [])
                if not values or values == previous:
                    continue
                self.provider_data[name] = values
                if [row[0] for row in previous] != [row[0] for row in values]:
                    self.draw_provider(name, values)
                    self.root.after_idle(self.dock)
                else:
                    for window, percent, reset, duration in values:
                        key = (name, window)
                        label, ring, _, _, diameter = self.clocks[key]
                        old_percent = next(row[1] for row in previous if row[0] == window)
                        if percent != old_percent:
                            label.configure(text=f"{window} {percent:.0f}%", fg=quota_color(percent))
                        self.clocks[key] = (label, ring, reset, duration, diameter)
                self.update_clocks()
        self.root.after(150, self.receive)


if __name__ == "__main__":
    root = tk.Tk()
    bar = Bar(root)
    if "--verify" in sys.argv:
        root.update()
        bar.corner = "bottom-right"
        now = time.time()
        bar.provider_data["Codex"] = [("5h", 40, now + 7200, 18000)]
        bar.refresh_layout()
        root.update()
        key = ("Codex", "5h")
        _, ring, *_ = bar.clocks[key]
        bar.show_clock_tip(type("Pointer", (), {"x_root": 100, "y_root": 100})(), key)
        assert bar.clock_tip_label.cget("text").startswith("reset in ")
        bar.hide_clock_tip()
        assert len(ring.find_all()) == 4
        bar.pickup(type("Pointer", (), {"x_root": root.winfo_x()+8, "y_root": root.winfo_y()+8})())
        x = root.winfo_x()
        bar.drag(type("Pointer", (), {"x_root": x-92, "y_root": root.winfo_y()+8})())
        root.update()
        assert root.winfo_x() == x-100
        assert nearest_corner(12, 12, 300, 50, 1920, 1080) == "top-left"
        assert nearest_corner(1500, 900, 300, 50, 1920, 1080) == "bottom-right"
        for corner in ("top-left", "top-right", "bottom-left", "bottom-right"):
            bar.corner = corner
            bar.refresh_layout()
            root.update()
            assert (root.winfo_x(), root.winfo_y()) == corner_position(
                corner, root.winfo_reqwidth(), root.winfo_reqheight(),
                root.winfo_screenwidth(), root.winfo_screenheight())
        if WINDOWS:
            assert root.attributes("-transparentcolor") == TRANSPARENCY_KEY
            assert root.cget("bg") == TRANSPARENCY_KEY
        print("Verified dragging and all four corner positions.")
        root.destroy()
    else:
        root.mainloop()
