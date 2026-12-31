"""
PC Tweaker - a 120-option Windows tweak utility.

Pure standard library (tkinter). Windows only at runtime, but the module
imports cleanly on any OS so it can be inspected/linted elsewhere.

Safety features:
  * Requests administrator elevation (UAC) on launch.
  * Exports every registry key it will touch to a timestamped .reg backup
    BEFORE applying, so changes can be rolled back by double-clicking the file.
  * Optional Windows System Restore point.
  * Every reversible tweak has a Revert that restores the Windows default.
  * Nothing runs until you tick boxes and press Apply.
"""
import os
import sys
import ctypes
import subprocess
import datetime

from tweaks import TWEAKS, DELETE, categories

APP_NAME = "PC Tweaker"
IS_WINDOWS = os.name == "nt"

# Where backups / logs go
BASE_DIR = os.path.join(os.path.expanduser("~"), "PCTweaker")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
LOG_FILE = os.path.join(BASE_DIR, "pctweaker.log")

# Hidden window flag for subprocess on Windows
_NO_WINDOW = 0x08000000 if IS_WINDOWS else 0


# --------------------------------------------------------------------------- #
#  Elevation / admin
# --------------------------------------------------------------------------- #
def is_admin():
    if not IS_WINDOWS:
        return True
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def relaunch_as_admin():
    """Re-launch the current script with a UAC elevation prompt."""
    params = " ".join(f'"{a}"' for a in sys.argv)
    ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)


# --------------------------------------------------------------------------- #
#  Logging
# --------------------------------------------------------------------------- #
def log(msg):
    os.makedirs(BASE_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{stamp}] {msg}"
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except Exception:
        pass
    return line


# --------------------------------------------------------------------------- #
#  Command execution
# --------------------------------------------------------------------------- #
def run(command):
    """Run a shell command, return (ok, output)."""
    try:
        res = subprocess.run(command, shell=True, capture_output=True, text=True,
                             creationflags=_NO_WINDOW, timeout=600)
        ok = res.returncode == 0
        out = (res.stdout or "") + (res.stderr or "")
        return ok, out.strip()
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)


def reg_command(t, direction):
    """Build the reg.exe command for a 'reg' tweak. direction = 'on' | 'off'."""
    full = f'{t["hive"]}\\{t["key"]}'
    value = t[direction]
    if value == DELETE:
        return f'reg delete "{full}" /v "{t["val"]}" /f'
    data = str(value)
    return f'reg add "{full}" /v "{t["val"]}" /t {t["vtype"]} /d "{data}" /f'


def keys_for(tweaks):
    """Unique registry keys that a set of reg tweaks will modify (for backup)."""
    seen = []
    for t in tweaks:
        if t["kind"] == "reg":
            key = f'{t["hive"]}\\{t["key"]}'
            if key not in seen:
                seen.append(key)
    return seen


def backup_keys(tweaks):
    """Export affected registry keys to a timestamped folder. Returns path."""
    keys = keys_for(tweaks)
    if not keys:
        return None
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    folder = os.path.join(BACKUP_DIR, stamp)
    os.makedirs(folder, exist_ok=True)
    for i, key in enumerate(keys):
        out_file = os.path.join(folder, f"key_{i:03}.reg")
        ok, _ = run(f'reg export "{key}" "{out_file}" /y')
        # Non-existent keys simply fail to export; that's fine.
    log(f"Backed up {len(keys)} registry key(s) to {folder}")
    return folder


def create_restore_point():
    ps = ('powershell -NoProfile -ExecutionPolicy Bypass -Command '
          '"Enable-ComputerRestore -Drive \'C:\\\'; '
          'Checkpoint-Computer -Description \'PC Tweaker\' -RestorePointType MODIFY_SETTINGS"')
    return run(ps)


def apply_tweak(t, direction):
    """Apply ('on') or revert ('off') a single tweak. Returns (ok, detail)."""
    if t["kind"] == "action" and direction == "off":
        return True, "no revert (one-shot action)"
    if t["kind"] == "reg":
        ok, out = run(reg_command(t, direction))
        return ok, out
    # cmd / action -> list of shell commands
    cmds = t.get(direction, [])
    results = []
    all_ok = True
    for c in cmds:
        ok, out = run(c)
        all_ok = all_ok and ok
        if out:
            results.append(out)
    return all_ok, " | ".join(results)


# --------------------------------------------------------------------------- #
#  GUI
# --------------------------------------------------------------------------- #
def run_gui():
    import tkinter as tk
    from tkinter import ttk, messagebox, scrolledtext

    # Colours (dark theme)
    BG = "#1e1f22"
    PANEL = "#2b2d31"
    CARD = "#313338"
    FG = "#e3e5e8"
    MUTED = "#9aa0a6"
    ACCENT = "#5865f2"
    OK = "#3ba55d"
    WARN = "#faa61a"
    DANGER = "#ed4245"

    root = tk.Tk()
    root.title(f"{APP_NAME} - 120 tweaks")
    root.geometry("980x720")
    root.minsize(820, 560)
    root.configure(bg=BG)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("TNotebook", background=BG, borderwidth=0)
    style.configure("TNotebook.Tab", background=PANEL, foreground=MUTED,
                    padding=(14, 7), borderwidth=0)
    style.map("TNotebook.Tab",
              background=[("selected", CARD)], foreground=[("selected", FG)])
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TCheckbutton", background=CARD, foreground=FG)
    style.map("TCheckbutton", background=[("active", CARD)])

    vars_by_tweak = {}   # id(t) -> tk.IntVar

    # ---- Header -----------------------------------------------------------
    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=16, pady=(14, 6))
    tk.Label(header, text="PC Tweaker", bg=BG, fg=FG,
             font=("Segoe UI Semibold", 18)).pack(side="left")
    admin_txt = "Administrator" if is_admin() else "NOT elevated - some tweaks will fail"
    admin_col = OK if is_admin() else DANGER
    tk.Label(header, text=f"  {admin_txt}", bg=BG, fg=admin_col,
             font=("Segoe UI", 10)).pack(side="left", padx=(6, 0))

    search_var = tk.StringVar()
    search = tk.Entry(header, textvariable=search_var, bg=PANEL, fg=FG,
                      insertbackground=FG, relief="flat", width=26,
                      font=("Segoe UI", 10))
    search.pack(side="right", ipady=5, ipadx=6)
    tk.Label(header, text="Filter:", bg=BG, fg=MUTED,
             font=("Segoe UI", 10)).pack(side="right", padx=(0, 6))

    tk.Label(root,
             text="Tick the tweaks you want, then Apply. A registry backup is made "
                  "automatically before changes. Use Revert to restore Windows defaults.",
             bg=BG, fg=MUTED, font=("Segoe UI", 9), justify="left",
             wraplength=940).pack(fill="x", padx=16, pady=(0, 8))

    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=12, pady=4)

    # keep references to row widgets so the filter can hide/show them
    rows = []  # list of (tweak, container_frame, var)

    def make_scrollable(parent):
        canvas = tk.Canvas(parent, bg=BG, highlightthickness=0)
        sb = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=BG)
        inner.bind("<Configure>",
                   lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        def _wheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _wheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        return inner

    risk_colour = {"": CARD, "medium": WARN, "high": DANGER}

    for cat in categories():
        tab = tk.Frame(notebook, bg=BG)
        notebook.add(tab, text=cat)
        inner = make_scrollable(tab)
        for t in [x for x in TWEAKS if x["cat"] == cat]:
            var = tk.IntVar(value=0)
            vars_by_tweak[id(t)] = var
            card = tk.Frame(inner, bg=CARD)
            card.pack(fill="x", padx=8, pady=3)
            # coloured risk strip
            strip = tk.Frame(card, bg=risk_colour.get(t["risk"], CARD), width=4)
            strip.pack(side="left", fill="y")
            body = tk.Frame(card, bg=CARD)
            body.pack(side="left", fill="x", expand=True, padx=8, pady=6)
            title = t["name"]
            if t["risk"]:
                title += f"   ({t['risk']} risk)"
            if t["kind"] == "action":
                title += "   [one-shot]"
            cb = tk.Checkbutton(body, text=title, variable=var, bg=CARD, fg=FG,
                                selectcolor=PANEL, activebackground=CARD,
                                activeforeground=FG, anchor="w",
                                font=("Segoe UI Semibold", 10))
            cb.pack(fill="x", anchor="w")
            tk.Label(body, text=t["desc"], bg=CARD, fg=MUTED, anchor="w",
                     justify="left", wraplength=820,
                     font=("Segoe UI", 9)).pack(fill="x", anchor="w")
            rows.append((t, card, var))

    # ---- Filter -----------------------------------------------------------
    def apply_filter(*_):
        q = search_var.get().lower().strip()
        for t, card, _var in rows:
            match = (q in t["name"].lower() or q in t["desc"].lower()
                     or q in t["cat"].lower())
            if match:
                if not card.winfo_ismapped():
                    card.pack(fill="x", padx=8, pady=3)
            else:
                card.pack_forget()
    search_var.trace_add("write", apply_filter)

    # ---- Selection helpers ------------------------------------------------
    def current_cat():
        return notebook.tab(notebook.select(), "text")

    def set_tab(value):
        cat = current_cat()
        for t, _c, var in rows:
            if t["cat"] == cat:
                var.set(value)

    def selected_tweaks():
        return [t for t, _c, var in rows if var.get()]

    # ---- Run engine -------------------------------------------------------
    def do(direction):
        chosen = selected_tweaks()
        if not chosen:
            messagebox.showinfo(APP_NAME, "Nothing selected. Tick some tweaks first.")
            return
        if not IS_WINDOWS:
            messagebox.showwarning(APP_NAME,
                "This build is running on a non-Windows OS, so tweaks won't be "
                "applied. Run the built .exe on Windows.")
            return
        verb = "apply" if direction == "on" else "revert"
        risky = [t for t in chosen if t["risk"] == "high"]
        warn = ""
        if risky:
            warn = "\n\nHIGH-RISK items selected:\n - " + \
                   "\n - ".join(t["name"] for t in risky)
        if not messagebox.askyesno(
                APP_NAME,
                f"{verb.capitalize()} {len(chosen)} tweak(s)?\n"
                f"A registry backup will be saved first.{warn}"):
            return

        folder = backup_keys(chosen)
        results = []
        ok_count = 0
        for t in chosen:
            ok, detail = apply_tweak(t, direction)
            ok_count += 1 if ok else 0
            status = "OK " if ok else "FAIL"
            results.append(f"[{status}] {t['name']}"
                           + (f"  -> {detail}" if detail and not ok else ""))
            log(f"{verb} {t['name']}: {'ok' if ok else 'FAIL'} {detail}")

        show_results(verb, ok_count, len(chosen), folder, results)

    def show_results(verb, ok_count, total, folder, results):
        win = tk.Toplevel(root, bg=BG)
        win.title(f"{APP_NAME} - results")
        win.geometry("640x460")
        tk.Label(win, text=f"{verb.capitalize()}: {ok_count}/{total} succeeded",
                 bg=BG, fg=FG, font=("Segoe UI Semibold", 12)).pack(pady=(12, 4))
        if folder:
            tk.Label(win, text=f"Backup: {folder}", bg=BG, fg=MUTED,
                     font=("Segoe UI", 9)).pack()
        box = scrolledtext.ScrolledText(win, bg=CARD, fg=FG, relief="flat",
                                        font=("Consolas", 9), wrap="word")
        box.pack(fill="both", expand=True, padx=12, pady=10)
        box.insert("1.0", "\n".join(results))
        box.configure(state="disabled")
        tk.Label(win,
                 text="A reboot or sign-out is recommended for some tweaks to take full effect.",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(pady=(0, 10))

    def restore_point():
        if not IS_WINDOWS:
            messagebox.showwarning(APP_NAME, "Only works on Windows.")
            return
        if not messagebox.askyesno(APP_NAME, "Create a System Restore point now?"):
            return
        ok, out = create_restore_point()
        if ok:
            messagebox.showinfo(APP_NAME, "Restore point created.")
        else:
            messagebox.showerror(APP_NAME,
                "Could not create a restore point.\n\n"
                "System Protection may be turned off for C:.\n\n" + out[:500])

    def open_backups():
        os.makedirs(BACKUP_DIR, exist_ok=True)
        if IS_WINDOWS:
            os.startfile(BACKUP_DIR)  # noqa: B606
        else:
            messagebox.showinfo(APP_NAME, BACKUP_DIR)

    # ---- Footer buttons ---------------------------------------------------
    footer = tk.Frame(root, bg=BG)
    footer.pack(fill="x", padx=16, pady=(4, 14))

    def mkbtn(parent, text, cmd, color, side="left"):
        b = tk.Button(parent, text=text, command=cmd, bg=color, fg="white",
                      activebackground=color, activeforeground="white",
                      relief="flat", font=("Segoe UI Semibold", 10),
                      padx=14, pady=8, cursor="hand2", borderwidth=0)
        b.pack(side=side, padx=4)
        return b

    mkbtn(footer, "Select all in tab", lambda: set_tab(1), PANEL)
    mkbtn(footer, "Clear tab", lambda: set_tab(0), PANEL)
    mkbtn(footer, "Apply selected", lambda: do("on"), ACCENT)
    mkbtn(footer, "Revert selected", lambda: do("off"), "#4e5058")
    mkbtn(footer, "Open backups", open_backups, PANEL, side="right")
    mkbtn(footer, "Restore point", restore_point, OK, side="right")

    root.mainloop()


def main():
    args = sys.argv[1:]
    if "--list" in args:
        for i, t in enumerate(TWEAKS, 1):
            r = f" [{t['risk']}]" if t["risk"] else ""
            print(f"{i:3}. [{t['cat']:<11}] {t['name']}{r}")
        print(f"\nTotal: {len(TWEAKS)} tweaks, {len(categories())} categories.")
        return
    if IS_WINDOWS and not is_admin() and "--no-elevate" not in args:
        relaunch_as_admin()
        return
    run_gui()


if __name__ == "__main__":
    main()
