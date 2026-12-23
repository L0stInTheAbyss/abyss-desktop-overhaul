#!/usr/bin/env python3
"""Abyss's Desktop Overhaul - installer (GUI + CLI).

Pick one of 12 anime theme presets and the components you want:
  accent    Windows accent colour, dark/light mode, accent palette (HKCU)
  windhawk  Windhawk + 5 official styler mods for taskbar / start menu / Explorer /
            notifications / Settings, tinted with the theme's glass colour (UAC)
  yasb      YASB top bar with a generated stylesheet for the selected theme
  files     Files (files.community) with theme colours, details layout, sorting shortcuts
  sortier   Sortier-Tools + context menu (also in Files -> 'Show more options')
  cursors   matching pink/cyan neon cursor set (.cur)
  steelar   Steelar display font for the top bar (personal use, 1001fonts)
  terminal  Windows Terminal theme + Oh My Posh prompt
  lockscreen  Synthwave lock screen image + HUD clock
  sounds    Synthesized Vaporwave sound scheme
  spotify   Spicetify theme for Spotify
  discord   Vencord theme for Discord
  wallpaper  12 Wallpaper Engine web wallpapers (one per theme)
  switcher  Abyss Theme Switcher desktop shortcut
  screensaver  Vaporwave screensaver (.scr)

Examples:
  python installer.py                                   # GUI
  python installer.py --list
  python installer.py --cli --theme 08 --components all --yes
  python installer.py --restore
"""
from __future__ import annotations

import argparse
import sys
import threading
import time
import traceback

from abyss_overhaul import __version__, cursors, extras, files_app, fonts, registry, sortier, themes, util, windhawk, yasb

COMPONENTS = [
    ("accent", "Windows-Akzent & Modus (Akzentfarbe, Dunkel/Hell, Palette)"),
    ("windhawk", "Windhawk-Styling (Taskbar, Start-Menü mit Verlauf, Explorer, Fenster-Ränder, Task-Manager, Brave-Tabs, Benachrichtigungen, Settings) – UAC"),
    ("yasb", "YASB Top-Bar (custom Leiste oben, Widgets, Autostart)"),
    ("files", "Files Datei-Manager (Theme-Farben, Sortier-Shortcuts, Toolbar)"),
    ("sortier", "Sortier-Tools + Kontextmenü (auch in Files unter 'Weitere Optionen')"),
    ("cursors", "Cursor-Set (Pink/Cyan Neon, passend zum Theme)"),
    ("steelar", "Steelar-Schrift für die Top-Bar (Download, Free for personal use)"),
    ("terminal", "Windows Terminal + Oh My Posh Prompt (Theme-Farbschema, Acryl, Powerline-Prompt)"),
    ("lockscreen", "Sperrbildschirm (Synthwave-Bild + HUD-Uhr via Windhawk)"),
    ("sounds", "Sound-Scheme (synthetisierte Vaporwave-Chimes für Logon, Benachrichtigungen, Fenster)"),
    ("spotify", "Spotify-Theme via Spicetify (VaporwaveSapphire)"),
    ("discord", "Discord-Theme via Vencord (Indigo/Pink)"),
    ("wallpaper", "12 Wallpaper-Engine-Web-Wallpapers (eine animierte Variante pro Theme)"),
    ("switcher", "Abyss Theme Switcher (Desktop-Verknüpfung: 12 Themes live umschalten)"),
    ("screensaver", "Vaporwave-Screensaver (AbyssVaporwave.scr, Neon-Grid + Steelar-Uhr)"),
]
ALL_IDS = [c[0] for c in COMPONENTS]


def parse_components(value: str):
    if not value or value == "all":
        return list(ALL_IDS)
    if value == "none":
        return []
    out = []
    for part in value.split(","):
        p = part.strip().lower()
        if p in ALL_IDS:
            out.append(p)
        elif p and p not in ("", "none"):
            raise SystemExit(f"Unbekannte Komponente: {p} (erlaubt: {', '.join(ALL_IDS)} oder all/none)")
    return out


def run_install(theme, components, log, opts):
    log(f"=== Abyss's Desktop Overhaul {__version__} ===")
    log(f"Theme: {theme['id']} · {theme['name']} ({theme['mode']})  Akzent {theme['accent']} / {theme['accent2']}")
    log(f"Komponenten: {', '.join(components) or 'keine'}")
    results = {}
    if "accent" in components:
        try:
            registry.apply(theme, log)
            results["accent"] = True
        except Exception as e:
            log(f"FEHLER Akzent: {e}")
            results["accent"] = False
    if "steelar" in components:
        results["steelar"] = fonts.install(log)
    if "yasb" in components:
        try:
            yasb.install(theme, log=log, autostart=opts.get("yasb_autostart", True), start=True)
            results["yasb"] = True
        except Exception as e:
            log(f"FEHLER YASB: {e}")
            results["yasb"] = False
    if "files" in components:
        try:
            files_app.apply(theme, log=log, dual_pane=opts.get("dual_pane", False), shortcuts=True, filter_header=True)
            files_app.shortcut(log)
            extras.files_integration(log)
            extras.system_cleanup(log)
            results["files"] = True
        except Exception as e:
            log(f"FEHLER Files: {e}")
            results["files"] = False
    if "sortier" in components:
        try:
            sortier.install(log=log, shortcut=True, context_menu=True)
            results["sortier"] = True
        except Exception as e:
            log(f"FEHLER Sortier-Tools: {e}")
            results["sortier"] = False
    if "cursors" in components:
        try:
            results["cursors"] = cursors.install(theme, log)
        except Exception as e:
            log(f"FEHLER Cursor: {e}")
            results["cursors"] = False
    if "terminal" in components:
        try:
            results["terminal"] = extras.terminal(theme, log)
        except Exception as e:
            log(f"FEHLER Terminal: {e}")
            results["terminal"] = False
    if "lockscreen" in components:
        try:
            results["lockscreen"] = extras.lockscreen(theme, log)
        except Exception as e:
            log(f"FEHLER Sperrbildschirm: {e}")
            results["lockscreen"] = False
    if "sounds" in components:
        try:
            results["sounds"] = extras.sounds(theme, log)
        except Exception as e:
            log(f"FEHLER Sounds: {e}")
            results["sounds"] = False
    if "spotify" in components:
        try:
            results["spotify"] = extras.spotify(theme, log)
        except Exception as e:
            log(f"FEHLER Spotify: {e}")
            results["spotify"] = False
    if "discord" in components:
        try:
            results["discord"] = extras.discord(theme, log)
        except Exception as e:
            log(f"FEHLER Discord: {e}")
            results["discord"] = False
    if "wallpaper" in components:
        try:
            results["wallpaper"] = extras.wallpaper(theme, log)
        except Exception as e:
            log(f"FEHLER Wallpaper: {e}")
            results["wallpaper"] = False
    if "switcher" in components:
        try:
            results["switcher"] = extras.switcher_shortcut(log)
        except Exception as e:
            log(f"FEHLER Theme-Switcher: {e}")
            results["switcher"] = False
    if "screensaver" in components:
        try:
            results["screensaver"] = extras.screensaver(log)
        except Exception as e:
            log(f"FEHLER Screensaver: {e}")
            results["screensaver"] = False
    if "windhawk" in components:
        try:
            results["windhawk"] = windhawk.install(theme, log)
        except Exception as e:
            log(f"FEHLER Windhawk: {e}")
            results["windhawk"] = False
    util.save_json(util.DATA_DIR / "last_install.json", {
        "version": __version__, "theme": theme["key"], "components": components,
        "options": opts, "results": results, "time": time.strftime("%Y-%m-%d %H:%M:%S"),
    })
    log("=== Fertig ===")
    for k, v in results.items():
        log(f"  {k}: {'OK' if v else 'FEHLER / übersprungen'}")
    log("Hinweis: Windows neu anmelden oder Explorer neu starten, falls einzelne Akzente noch alt aussehen.")
    log("Backup & Restore: python installer.py --restore")
    return results


def run_restore(log):
    log("=== Restore aus Backup ===")
    ok = False
    ok = registry.restore(log) or ok
    try:
        ok = files_app.restore(log) or ok
    except Exception as e:
        log(f"Files-Restore: {e}")
    try:
        ok = yasb.restore(log) or ok
    except Exception as e:
        log(f"YASB-Restore: {e}")
    try:
        ok = cursors.restore(log) or ok
    except Exception as e:
        log(f"Cursor-Restore: {e}")
    try:
        sortier.unregister_context_menu(log)
        p = util.DATA_DIR / "tmp"
        last = util.load_json(util.DATA_DIR / "last_install.json", {}) or {}
        if "windhawk" in (last.get("components") or []):
            windhawk.remove_script(log)
    except Exception as e:
        log(f"Aufräumen: {e}")
    log("=== Restore beendet (YASB/Files-Programme bleiben installiert; Deinstallieren: winget uninstall AmN.yasb / FilesCommunity.Files) ===")


# =========================================================================== GUI
def run_gui():
    import tkinter as tk
    from tkinter import ttk, colorchooser, messagebox, scrolledtext

    BG, PANEL, INK = "#120e3f", "#1b1550", "#0d0a30"
    TXT, MUTED, PINK, CYAN = "#f0ecff", "#ada6e8", "#ff5bd0", "#35e0ff"

    root = tk.Tk()
    root.title(f"Abyss's Desktop Overhaul {__version__}")
    root.configure(bg=BG)
    root.geometry("1040x760")
    root.minsize(940, 700)

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass
    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=BG, foreground=TXT, font=("Segoe UI Variable", 10))
    style.configure("Muted.TLabel", background=BG, foreground=MUTED, font=("Segoe UI Variable", 9))
    style.configure("Title.TLabel", background=BG, foreground=PINK, font=("Segoe UI Variable Display", 20, "bold"))
    style.configure("Sub.TLabel", background=BG, foreground=CYAN, font=("Segoe UI Variable", 10))
    style.configure("TCheckbutton", background=BG, foreground=TXT, font=("Segoe UI Variable", 10))
    style.configure("TRadiobutton", background=PANEL, foreground=TXT, font=("Segoe UI Variable", 10))
    style.configure("TButton", background=PANEL, foreground=TXT, font=("Segoe UI Variable", 10))
    style.map("TButton", background=[("active", "#2c2380")])
    style.configure("Accent.TButton", background=PINK, foreground="#1a0a2a", font=("Segoe UI Variable", 11, "bold"))
    style.map("Accent.TButton", background=[("active", CYAN)])
    style.configure("Vertical.TScrollbar", background=PANEL, troughcolor=INK, arrowcolor=TXT)

    header = ttk.Frame(root)
    header.pack(fill="x", padx=18, pady=(14, 6))
    ttk.Label(header, text="✦ Abyss's Desktop Overhaul", style="Title.TLabel").pack(anchor="w")
    ttk.Label(header, text="12 Anime-Themes · Windhawk-Styling · YASB Top-Bar · Files · Sortier-Tools · Cursor · Steelar",
              style="Sub.TLabel").pack(anchor="w", pady=(2, 0))

    body = ttk.Frame(root)
    body.pack(fill="both", expand=True, padx=18, pady=6)
    body.columnconfigure(0, weight=3)
    body.columnconfigure(1, weight=2)
    body.rowconfigure(0, weight=1)

    # ---------------- theme list + preview ----------------
    left = ttk.Frame(body)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    left.rowconfigure(0, weight=1)
    left.columnconfigure(0, weight=1)
    canvas = tk.Canvas(left, bg=BG, highlightthickness=0, height=300)
    canvas.grid(row=0, column=0, sticky="nsew")
    sb = ttk.Scrollbar(left, orient="vertical", command=canvas.yview)
    sb.grid(row=0, column=1, sticky="ns")
    canvas.configure(yscrollcommand=sb.set)
    list_frame = tk.Frame(canvas, bg=BG)
    canvas.create_window((0, 0), window=list_frame, anchor="nw")
    list_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

    selected = tk.StringVar(value="08")
    swatch_canvas = tk.Canvas(left, bg=INK, highlightthickness=0, height=64)
    swatch_canvas.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 4))
    desc_lbl = ttk.Label(left, text="", style="Muted.TLabel", wraplength=560, justify="left")
    desc_lbl.grid(row=2, column=0, columnspan=2, sticky="w")

    def update_preview(*_):
        t = themes.find_theme(selected.get())
        swatch_canvas.delete("all")
        cols = [t["accent"], t["accent2"], "#" + t["glass"][3:], t["text"], t["muted"]]
        w = max(480, swatch_canvas.winfo_width() or 560)
        bw = w // len(cols)
        for i, c in enumerate(cols):
            swatch_canvas.create_rectangle(i * bw, 0, (i + 1) * bw, 64, fill=c, outline="#2c2380")
        desc_lbl.configure(text=f"{t['id']} · {t['name']} — {t['tag']}\n{t['desc']}\n"
                                f"Akzent {t['accent']} · Sekundär {t['accent2']} · {'dunkel' if t['mode']=='dark' else 'hell'} · Glas-Blur {t['blur']} · Display-Font {t['display']}")

    for t in themes.THEMES:
        row = tk.Frame(list_frame, bg=PANEL, highlightbackground="#2c2380", highlightthickness=1)
        row.pack(fill="x", pady=2, padx=2)
        rb = ttk.Radiobutton(row, text=f"{t['id']}  {t['name']}   ·   {t['tag']}", value=t["id"], variable=selected, command=update_preview)
        rb.pack(side="left", padx=8, pady=5)
        for c in (t["accent"], t["accent2"], "#" + t["glass"][3:]):
            tk.Label(row, bg=c, width=2, height=1, relief="flat").pack(side="right", padx=2, pady=6)

    # ---------------- right: components + settings ----------------
    right = ttk.Frame(body)
    right.grid(row=0, column=1, sticky="nsew")
    ttk.Label(right, text="Komponenten", style="Sub.TLabel").pack(anchor="w")
    comp_vars = {}
    for cid, label in COMPONENTS:
        v = tk.BooleanVar(value=True)
        comp_vars[cid] = v
        ttk.Checkbutton(right, text=label, variable=v).pack(anchor="w", pady=1)
    btn_row = ttk.Frame(right)
    btn_row.pack(anchor="w", pady=(4, 6))
    ttk.Button(btn_row, text="Alle", command=lambda: [v.set(True) for v in comp_vars.values()]).pack(side="left", padx=(0, 4))
    ttk.Button(btn_row, text="Keine", command=lambda: [v.set(False) for v in comp_vars.values()]).pack(side="left")

    ttk.Label(right, text="Einstellungen", style="Sub.TLabel").pack(anchor="w", pady=(8, 2))
    opt = dict(accent="", accent2="", blur=22, tint_alpha=0.85)
    acc_lbl = ttk.Label(right, text="Akzent überschreiben: (Preset)", style="Muted.TLabel")
    acc_lbl.pack(anchor="w")

    def pick(key, label, lbl):
        def _choose():
            t = themes.find_theme(selected.get())
            cur = opt.get(key) or t["accent" if key == "accent" else "accent2"]
            c = colorchooser.askcolor(color=cur, parent=root, title=label)
            if c and c[1]:
                opt[key] = c[1].lower()
                lbl.configure(text=f"Akzent überschreiben: {opt[key]}")
        return _choose

    acc2_lbl = ttk.Label(right, text="Sekundär überschreiben: (Preset)", style="Muted.TLabel")
    acc2_lbl.pack(anchor="w")
    bcol = ttk.Frame(right)
    bcol.pack(anchor="w", pady=2)
    ttk.Button(bcol, text="Akzentfarbe wählen", command=pick("accent", "Akzentfarbe", acc_lbl)).pack(side="left", padx=(0, 4))
    ttk.Button(bcol, text="Sekundärfarbe wählen", command=pick("accent2", "Sekundärfarbe", acc2_lbl)).pack(side="left", padx=(0, 4))
    ttk.Button(bcol, text="Zurücksetzen", command=lambda: (opt.update(accent="", accent2=""), acc_lbl.configure(text="Akzent überschreiben: (Preset)"), acc2_lbl.configure(text="Sekundär überschreiben: (Preset)"))).pack(side="left")

    blur_var = tk.IntVar(value=22)
    ttk.Label(right, text="Glas-Blur (12–28 px):").pack(anchor="w", pady=(8, 0))
    tk.Scale(right, from_=12, to=28, orient="horizontal", variable=blur_var, bg=BG, fg=TXT, highlightthickness=0, troughcolor=PANEL, activebackground=CYAN, length=260).pack(anchor="w")
    alpha_var = tk.DoubleVar(value=0.85)
    ttk.Label(right, text="Glas-Deckkraft (0.50–1.00):").pack(anchor="w")
    tk.Scale(right, from_=0.50, to=1.00, resolution=0.01, orient="horizontal", variable=alpha_var, bg=BG, fg=TXT, highlightthickness=0, troughcolor=PANEL, activebackground=CYAN, length=260).pack(anchor="w")
    auto_var = tk.BooleanVar(value=True)
    dual_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(right, text="YASB mit Windows starten", variable=auto_var).pack(anchor="w", pady=(4, 0))
    ttk.Checkbutton(right, text="Files: Dual-Pane in jedem neuen Tab", variable=dual_var).pack(anchor="w")

    action_row = ttk.Frame(right)
    action_row.pack(anchor="w", pady=(10, 4))
    install_btn = ttk.Button(action_row, text="✦ Installieren", style="Accent.TButton")
    install_btn.pack(side="left", padx=(0, 6))
    restore_btn = ttk.Button(action_row, text="Backup wiederherstellen")
    restore_btn.pack(side="left")

    # ---------------- log ----------------
    log_box = scrolledtext.ScrolledText(root, height=10, bg=INK, fg=CYAN, insertbackground=CYAN,
                                        font=("Cascadia Mono", 9), relief="flat", padx=8, pady=6)
    log_box.pack(fill="both", expand=False, padx=18, pady=(4, 12))
    log_box.insert("end", "Bereit. Wähle ein Theme und klicke auf 'Installieren'. Windhawk benötigt einen UAC-Klick.\n")

    def log(msg):
        def _append():
            log_box.insert("end", str(msg) + "\n")
            log_box.see("end")
        try:
            root.after(0, _append)
        except Exception:
            pass

    def set_busy(busy):
        def _set():
            install_btn.configure(state="disabled" if busy else "normal")
            restore_btn.configure(state="disabled" if busy else "normal")
        root.after(0, _set)

    def do_install():
        base = themes.find_theme(selected.get())
        comps = [cid for cid, _ in COMPONENTS if comp_vars[cid].get()]
        if not comps:
            messagebox.showinfo("Abyss's Desktop Overhaul", "Bitte mindestens eine Komponente auswählen.")
            return
        t = themes.with_overrides(base, accent=opt.get("accent") or None, accent2=opt.get("accent2") or None,
                                  blur=blur_var.get(), tint_alpha=alpha_var.get())
        opts = {"yasb_autostart": bool(auto_var.get()), "dual_pane": bool(dual_var.get())}
        set_busy(True)

        def worker():
            try:
                run_install(t, comps, log, opts)
            except Exception:
                log("Unerwarteter Fehler:\n" + traceback.format_exc())
            finally:
                set_busy(False)
        threading.Thread(target=worker, daemon=True).start()

    def do_restore():
        if not messagebox.askyesno("Backup wiederherstellen", "Registry, Files, YASB & Cursor aus dem Backup wiederherstellen und Windhawk-Mods entfernen?"):
            return
        set_busy(True)

        def worker():
            try:
                run_restore(log)
            except Exception:
                log("Fehler beim Restore:\n" + traceback.format_exc())
            finally:
                set_busy(False)
        threading.Thread(target=worker, daemon=True).start()

    install_btn.configure(command=do_install)
    restore_btn.configure(command=do_restore)
    update_preview()
    swatch_canvas.bind("<Configure>", update_preview)
    root.mainloop()


# =========================================================================== main
def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Abyss's Desktop Overhaul installer")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    ap.add_argument("--list", action="store_true", help="12 Themes + Komponenten auflisten")
    ap.add_argument("--theme", default="08", help="Theme: 01-12 oder Key (z. B. vaporwave_sapphire)")
    ap.add_argument("--components", default="all", help="all | none | komma-liste: " + ",".join(ALL_IDS))
    ap.add_argument("--accent", default=None, help="Akzentfarbe überschreiben (#rrggbb)")
    ap.add_argument("--accent2", default=None, help="Sekundärfarbe überschreiben (#rrggbb)")
    ap.add_argument("--blur", type=int, default=None, help="Glas-Blur 12-28")
    ap.add_argument("--tint-alpha", type=float, default=None, help="Glas-Deckkraft 0.5-1.0")
    ap.add_argument("--no-yasb-autostart", action="store_true")
    ap.add_argument("--dual-pane", action="store_true", help="Files: Dual-Pane in jedem neuen Tab")
    ap.add_argument("--cli", action="store_true", help="ohne GUI ausführen")
    ap.add_argument("--yes", action="store_true", help="ohne Rückfrage (für --cli)")
    ap.add_argument("--restore", action="store_true", help="Backup wiederherstellen")
    args = ap.parse_args(argv)

    if args.list:
        print(f"Abyss's Desktop Overhaul {__version__}\n")
        print("Themes:")
        for t in themes.THEMES:
            print(f"  {t['id']}  {t['key']:<22} {t['name']:<24} {t['mode']:<5} accent {t['accent']} / {t['accent2']}  ({t['tag']})")
        print("\nKomponenten: " + ", ".join(ALL_IDS))
        return 0

    def cprint(msg):
        print(msg, flush=True)

    if args.restore:
        run_restore(cprint)
        return 0

    if not args.cli:
        if not args.yes and len(sys.argv) == 1:
            run_gui()
            return 0
    base = themes.find_theme(args.theme)
    if not base:
        print(f"Theme nicht gefunden: {args.theme}. Nutze --list.", file=sys.stderr)
        return 2
    comps = parse_components(args.components)
    t = themes.with_overrides(base, accent=args.accent, accent2=args.accent2, blur=args.blur, tint_alpha=args.tint_alpha)
    if not args.yes:
        print(f"Theme: {t['id']} {t['name']} | Komponenten: {', '.join(comps)}")
        print(f"Akzent {t['accent']} / {t['accent2']} · {t['mode']} · Blur {t['blur']}")
        if input("Installieren? [j/N] ").strip().lower() not in ("j", "y", "ja", "yes"):
            print("Abgebrochen.")
            return 0
    res = run_install(t, comps, cprint, {"yasb_autostart": not args.no_yasb_autostart, "dual_pane": args.dual_pane})
    failed = [k for k, v in res.items() if v is False]
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
