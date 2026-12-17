"""pacer - interval workout timer with work/rest rounds and saved presets."""
import json
import os
import sys
import tkinter as tk
from tkinter import ttk, simpledialog

NAME = "pacer"
DEFAULT_PRESETS = {"Tabata": {"warmup": 10, "work": 20, "rest": 10, "rounds": 8},
                   "Quick HIIT": {"warmup": 5, "work": 30, "rest": 15, "rounds": 6}}


def config_dir():
    base = os.environ.get("APPDATA") if sys.platform.startswith("win") else None
    base = base or os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def build_schedule(warmup, work, rest, rounds):
    """Return a list of (phase, seconds, round_number)."""
    plan = []
    if warmup > 0:
        plan.append(("Warm-up", warmup, 0))
    for r in range(1, rounds + 1):
        plan.append(("Work", work, r))
        if rest > 0 and r < rounds:
            plan.append(("Rest", rest, r))
    return plan


def fmt(sec):
    return "%02d:%02d" % divmod(max(0, int(sec)), 60)


def validate(values):
    """values: dict of strings. Returns (dict of ints, error or None)."""
    out = {}
    limits = {"warmup": (0, 3600), "work": (1, 3600), "rest": (0, 3600), "rounds": (1, 99)}
    for k, (lo, hi) in limits.items():
        try:
            n = int(str(values[k]).strip())
        except (ValueError, KeyError):
            return None, "%s must be a whole number." % k.capitalize()
        if not lo <= n <= hi:
            return None, "%s must be between %d and %d." % (k.capitalize(), lo, hi)
        out[k] = n
    return out, None


class App:
    COLORS = {"Warm-up": "#f2c94c", "Work": "#eb5757", "Rest": "#27ae60", "Done": "#2d9cdb",
              "Ready": "#dddddd"}

    def __init__(self, root):
        self.root = root
        root.title("pacer")
        root.minsize(380, 420)
        self.path = os.path.join(config_dir(), "presets.json")
        self.presets = self.load()
        self.vars = {k: tk.StringVar(value=str(v)) for k, v in
                     {"warmup": 5, "work": 30, "rest": 15, "rounds": 6}.items()}
        self.plan = []
        self.idx = 0
        self.left = 0
        self.job = None
        self.running = False
        self.preset = tk.StringVar()
        self.msg = tk.StringVar()
        self.build()
        self.refresh_presets()

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            return {k: v for k, v in data.items() if validate(v)[0]}
        except (OSError, ValueError, AttributeError, TypeError):
            return dict(DEFAULT_PRESETS)

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.presets, f, indent=1)
        except OSError:
            self.msg.set("Could not save presets.")

    def build(self):
        f = ttk.Frame(self.root, padding=10)
        f.pack(fill="both", expand=True)
        grid = ttk.Frame(f)
        grid.pack(fill="x")
        for i, (k, label) in enumerate([("warmup", "Warm-up (s)"), ("work", "Work (s)"),
                                        ("rest", "Rest (s)"), ("rounds", "Rounds")]):
            ttk.Label(grid, text=label).grid(row=i // 2, column=(i % 2) * 2, sticky="w", padx=4, pady=2)
            ttk.Entry(grid, textvariable=self.vars[k], width=6).grid(row=i // 2, column=(i % 2) * 2 + 1)
        pre = ttk.Frame(f)
        pre.pack(fill="x", pady=6)
        self.combo = ttk.Combobox(pre, textvariable=self.preset, state="readonly", width=18)
        self.combo.pack(side="left")
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.load_preset())
        ttk.Button(pre, text="Save preset (Ctrl+S)", command=self.save_preset).pack(side="left", padx=4)
        ttk.Button(pre, text="Delete", command=self.delete_preset).pack(side="left")
        self.canvas = tk.Label(f, text="Ready", font=("Helvetica", 22, "bold"), bg=self.COLORS["Ready"], height=2)
        self.canvas.pack(fill="x", pady=6)
        self.clock = ttk.Label(f, text="00:00", font=("Helvetica", 56, "bold"))
        self.clock.pack()
        self.info = ttk.Label(f, text="")
        self.info.pack()
        ctrl = ttk.Frame(f)
        ctrl.pack(pady=8)
        ttk.Button(ctrl, text="Start / Pause (Space)", command=self.toggle).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Skip (N)", command=self.skip).pack(side="left", padx=3)
        ttk.Button(ctrl, text="Reset (R)", command=self.reset).pack(side="left", padx=3)
        ttk.Label(f, textvariable=self.msg, foreground="#b00020").pack()
        r = self.root
        r.bind("<space>", self.on_space)
        r.bind("<n>", lambda e: self.skip() if self.focus_ok(e) else None)
        r.bind("<r>", lambda e: self.reset() if self.focus_ok(e) else None)
        r.bind("<Control-s>", lambda e: self.save_preset())
        r.bind("<Command-s>", lambda e: self.save_preset())

    def focus_ok(self, event):
        return not isinstance(event.widget, (tk.Entry, ttk.Entry, ttk.Combobox))

    def on_space(self, event):
        if self.focus_ok(event):
            self.toggle()
            return "break"

    def values(self):
        return validate({k: v.get() for k, v in self.vars.items()})

    def refresh_presets(self):
        self.combo["values"] = sorted(self.presets)

    def load_preset(self):
        p = self.presets.get(self.preset.get())
        if p:
            for k in self.vars:
                self.vars[k].set(str(p[k]))
            self.reset()

    def save_preset(self):
        vals, err = self.values()
        if err:
            self.msg.set(err)
            return
        name = simpledialog.askstring("Save preset", "Preset name:", parent=self.root)
        if name and name.strip():
            self.presets[name.strip()[:40]] = vals
            self.save()
            self.refresh_presets()
            self.preset.set(name.strip()[:40])
            self.msg.set("")

    def delete_preset(self):
        if self.preset.get() in self.presets:
            del self.presets[self.preset.get()]
            self.preset.set("")
            self.save()
            self.refresh_presets()

    def toggle(self):
        if self.running:
            self.running = False
            self.root.after_cancel(self.job)
            self.info.config(text="Paused")
            return
        if not self.plan or self.idx >= len(self.plan):
            vals, err = self.values()
            if err:
                self.msg.set(err)
                return
            self.msg.set("")
            self.plan = build_schedule(vals["warmup"], vals["work"], vals["rest"], vals["rounds"])
            self.idx = 0
            self.left = self.plan[0][1]
        self.running = True
        self.show()
        self.job = self.root.after(1000, self.tick)

    def tick(self):
        if not self.running:
            return
        self.left -= 1
        if self.left <= 0:
            self.idx += 1
            self.root.bell()
            if self.idx >= len(self.plan):
                self.finish()
                return
            self.left = self.plan[self.idx][1]
        self.show()
        self.job = self.root.after(1000, self.tick)

    def skip(self):
        if not self.plan or self.idx >= len(self.plan):
            return
        self.left = 1 if self.running else 0
        if not self.running:
            self.idx += 1
            if self.idx >= len(self.plan):
                self.finish()
                return
            self.left = self.plan[self.idx][1]
            self.show()

    def finish(self):
        self.running = False
        self.canvas.config(text="Done", bg=self.COLORS["Done"])
        self.clock.config(text="00:00")
        self.info.config(text="Workout complete.")

    def show(self):
        phase, _, rnd = self.plan[self.idx]
        self.canvas.config(text=phase, bg=self.COLORS[phase])
        self.clock.config(text=fmt(self.left))
        total = sum(p[1] for p in self.plan[self.idx:]) - (self.plan[self.idx][1] - self.left)
        rounds = max(p[2] for p in self.plan)
        label = "Round %d of %d" % (rnd, rounds) if rnd else "Get ready"
        self.info.config(text="%s   |   %s remaining" % (label, fmt(total)))

    def reset(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        self.running = False
        self.plan, self.idx = [], 0
        self.canvas.config(text="Ready", bg=self.COLORS["Ready"])
        self.clock.config(text="00:00")
        self.info.config(text="")


def main(_autoclose_ms=None):
    root = tk.Tk()
    App(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()
