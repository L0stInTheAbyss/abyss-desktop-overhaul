#!/usr/bin/env pythonw
"""Abyss Theme Switcher - switch between the 12 themes live.

GUI:   pythonw switcher.pyw
CLI:   python switcher.pyw --theme 08  |  --list
"""
from __future__ import annotations

import argparse
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from abyss_overhaul import themes, switcher  # noqa: E402


def cli(argv):
    ap = argparse.ArgumentParser(description="Abyss Theme Switcher")
    ap.add_argument("--theme", help="01-12 oder Key (z. B. vaporwave_sapphire)")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args(argv)
    if args.list or not args.theme:
        for t in themes.THEMES:
            print(f"  {t['id']}  {t['key']:<22} {t['name']}")
        return 0
    t = themes.find_theme(args.theme)
    if not t:
        print("Theme nicht gefunden:", args.theme, file=sys.stderr)
        return 2
    switcher.apply_theme(t, print)
    return 0


def gui():
    import tkinter as tk
    from tkinter import ttk

    BG, PANEL, INK = "#120e3f", "#1b1550", "#0d0a30"
    TXT, MUTED, PINK, CYAN = "#f0ecff", "#ada6e8", "#ff5bd0", "#35e0ff"

    root = tk.Tk()
    root.title("✦ Abyss Theme Switcher")
    root.configure(bg=BG)
    root.geometry("760x560")
    root.minsize(700, 520)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("TLabel", background=BG, foreground=TXT, font=("Segoe UI Variable", 10))
    style.configure("Title.TLabel", background=BG, foreground=PINK, font=("Segoe UI Variable Display", 20, "bold"))
    style.configure("Sub.TLabel", background=BG, foreground=CYAN, font=("Segoe UI Variable", 10))
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Segoe UI Variable", 9))
    style.configure("Accent.TButton", background=PINK, foreground="#1a0a2a", font=("Segoe UI Variable", 10, "bold"))
    style.map("Accent.TButton", background=[("active", CYAN)])

    ttk.Label(root, text="✦ Abyss Theme Switcher", style="Title.TLabel").pack(anchor="w", padx=18, pady=(14, 0))
    ttk.Label(root, text="Wechselt live: Akzentfarbe · YASB-Bar · Files · Terminal · Cursor · Wallpaper-Engine-Wallpaper",
              style="Sub.TLabel").pack(anchor="w", padx=18, pady=(2, 8))

    grid = tk.Frame(root, bg=BG)
    grid.pack(fill="both", expand=True, padx=14)

    status = ttk.Label(root, text="Bereit.", style="Muted.TLabel")
    status.pack(anchor="w", padx=18, pady=(4, 12))

    buttons = []

    def apply_async(t):
        for b in buttons:
            b.configure(state="disabled")
        status.configure(text=f"Wende an: {t['name']} …")

        def worker():
            try:
                res = switcher.apply_theme(t, None)
                ok = all(res.values())
                msg = f"{t['id']} · {t['name']} aktiv" + ("" if ok else "  (einige Teile übersprungen)")
            except Exception as e:
                msg = f"Fehler: {e}"
            root.after(0, lambda: (status.configure(text=msg), [b.configure(state="normal") for b in buttons]))
        threading.Thread(target=worker, daemon=True).start()

    for i, t in enumerate(themes.THEMES):
        col, row = i % 2, i // 2
        card = tk.Frame(grid, bg=PANEL, highlightbackground="#2c2380", highlightthickness=1)
        card.grid(row=row, column=col, sticky="ew", padx=4, pady=3)
        grid.columnconfigure(col, weight=1)
        for c in (t["accent"], t["accent2"], "#" + t["glass"][3:]):
            tk.Label(card, bg=c, width=2, height=2).pack(side="left", padx=(6, 0), pady=6)
        txt = tk.Frame(card, bg=PANEL)
        txt.pack(side="left", padx=8, fill="x", expand=True)
        tk.Label(txt, text=f"{t['id']}  {t['name']}", bg=PANEL, fg=TXT, font=("Segoe UI Variable", 11, "bold"), anchor="w").pack(anchor="w")
        tk.Label(txt, text=t["tag"], bg=PANEL, fg=MUTED, font=("Segoe UI Variable", 8), anchor="w").pack(anchor="w")
        b = ttk.Button(card, text="Anwenden", style="Accent.TButton", command=lambda tt=t: apply_async(tt))
        b.pack(side="right", padx=8)
        buttons.append(b)

    root.mainloop()
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.exit(cli(sys.argv[1:]))
    sys.exit(gui())
