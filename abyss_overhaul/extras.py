"""Optional extras: Windows Terminal + Oh My Posh, Spotify (Spicetify), Discord (Vencord theme),
and lock screen (synthwave image + CSP)."""
from __future__ import annotations

import json
import math
import os
import shutil
import string
import struct
import subprocess
import time
import wave
import winreg
from pathlib import Path

from . import themes, util

HKCU = winreg.HKEY_CURRENT_USER
APPDATA = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))


# =========================================================================== Terminal + Oh My Posh
WT_SETTINGS = [
    LOCAL / "Packages" / "Microsoft.WindowsTerminal_8wekyb3d8bbwe" / "LocalState" / "settings.json",
    LOCAL / "Microsoft" / "Windows Terminal" / "settings.json",
]


def _omp_theme_path():
    return Path.home() / "Documents" / "WindowsPowerShell" / "vaporwave-sapphire.omp.json"


def _patch_profile(profile: Path, omp_theme: Path):
    if not profile.parent.exists():
        return
    txt = profile.read_text(encoding="utf-8-sig", errors="replace") if profile.exists() else ""
    if profile.exists():
        bdir = util.ensure_dir(util.BACKUP_DIR / "terminal")
        if not (bdir / (profile.name + ".backup")).exists():
            shutil.copy2(profile, bdir / (profile.name + ".backup"))
    start, end = "# >>> Abyss's Desktop Overhaul: Oh My Posh >>>", "# <<< Abyss's Desktop Overhaul: Oh My Posh <<<"
    if start in txt and end in txt:
        a = txt.index(start); b = txt.index(end) + len(end)
        txt = (txt[:a] + txt[b:]).rstrip() + "\n"
    block = (start + "\n"
             "$ompTheme = '" + str(omp_theme) + "'\n"
             "if (Test-Path $ompTheme) {\n"
             "    if (Get-Command oh-my-posh -ErrorAction SilentlyContinue) {\n"
             "        oh-my-posh init pwsh --config $ompTheme | Invoke-Expression\n"
             "    } elseif (Test-Path \"$env:LOCALAPPDATA\\Programs\\oh-my-posh\\bin\\oh-my-posh.exe\") {\n"
             "        & \"$env:LOCALAPPDATA\\Programs\\oh-my-posh\\bin\\oh-my-posh.exe\" init pwsh --config $ompTheme | Invoke-Expression\n"
             "    }\n"
             "}\n" + end + "\n")
    profile.write_text(txt.rstrip() + "\n\n" + block, encoding="utf-8-sig")


def terminal(theme: dict, log=None):
    wt = next((p for p in WT_SETTINGS if p.is_file()), None)
    g = themes.glass_rgb(theme)
    accent, accent2, text = theme["accent"], theme["accent2"], theme["text"]
    bg = themes.rgb_to_hex(themes.scale(g, 0.80))
    main = themes.rgb_to_hex(g)
    elev = themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.10))
    if wt:
        bdir = util.ensure_dir(util.BACKUP_DIR / "terminal")
        if not (bdir / "settings.backup.json").exists():
            shutil.copy2(wt, bdir / "settings.backup.json")
        try:
            d = json.loads(wt.read_text(encoding="utf-8-sig"))
        except Exception:
            d = {}
        scheme = {
            "name": theme["name"], "background": bg, "foreground": text,
            "black": main, "red": "#ff5b7a", "green": "#5be8b0", "yellow": "#ffd27a", "blue": "#5b8cff",
            "purple": "#c77dff", "cyan": accent2, "white": "#e8e3ff",
            "brightBlack": themes.rgb_to_hex(themes.mix(muted := theme["muted"], bg, 0.25)),
            "brightRed": "#ff8fa3", "brightGreen": "#8fffc2", "brightYellow": "#ffe7a3", "brightBlue": "#8fb3ff",
            "brightPurple": themes.rgb_to_hex(themes.mix(accent, (255, 255, 255), 0.35)), "brightCyan": themes.rgb_to_hex(themes.mix(accent2, (255, 255, 255), 0.4)),
            "brightWhite": "#ffffff", "cursorColor": accent, "selectionBackground": accent,
        }
        d["schemes"] = [s for s in d.get("schemes", []) if s.get("name") != theme["name"]] + [scheme]
        defaults = d.setdefault("profiles", {}).setdefault("defaults", {})
        defaults["colorScheme"] = theme["name"]
        defaults["padding"] = "12"
        defaults["opacity"] = 86
        defaults["useAcrylic"] = True
        d["theme"] = {
            "name": theme["name"],
            "tab": {"background": elev, "unfocusedBackground": main, "hoverBackground": themes.rgb_to_hex(themes.mix(g, accent2, 0.18))},
            "tabRow": {"background": main, "unfocusedBackground": bg, "useMica": True},
            "window": {"applicationTheme": "dark" if theme["mode"] == "dark" else "light", "useMica": True},
        }
        d["showTabsInTitlebar"] = True
        wt.write_text(json.dumps(d, indent=4, ensure_ascii=False), encoding="utf-8")
        if log:
            log(f"Windows Terminal: Farbschema '{theme['name']}' + Acryl/Tabs gesetzt.")
    if not shutil.which("oh-my-posh"):
        ok, out = util.winget_install("JanDeDobbeleer.OhMyPosh", log=log)
        if not ok:
            if log:
                log("Oh My Posh konnte nicht installiert werden – Terminal-Farben sind trotzdem gesetzt.")
            return True
    omp_path = _omp_theme_path()
    util.ensure_dir(omp_path.parent)
    fg_on_pill = themes.contrast_text(accent)
    omp = {
        "$schema": "https://raw.githubusercontent.com/JanDeDobbeleer/oh-my-posh/main/themes/schema.json",
        "version": 3, "final_space": True,
        "blocks": [
            {"type": "prompt", "alignment": "left", "segments": [
                {"type": "text", "style": "plain", "foreground": accent, "template": "\u2726 "},
                {"type": "path", "style": "powerline", "powerline_symbol": "\ue0b0", "foreground": fg_on_pill, "background": accent,
                 "template": " \U000F024B {{ .Path }} ", "properties": {"style": "folder", "folder_separator_icon": " \ue0b1 "}},
                {"type": "git", "style": "powerline", "powerline_symbol": "\ue0b0", "foreground": fg_on_pill, "background": accent2,
                 "template": " {{ .HEAD }}{{ if .Working.Changed }} \u25cf{{ end }} ",
                 "properties": {"branch_icon": "\ue0a0 ", "fetch_status": True}},
                {"type": "executiontime", "style": "powerline", "powerline_symbol": "\ue0b0", "foreground": text, "background": elev,
                 "template": " {{ .FormattedMs }} ", "properties": {"threshold": 2000}},
                {"type": "time", "style": "powerline", "powerline_symbol": "\ue0b0", "foreground": fg_on_pill, "background": themes.rgb_to_hex(themes.mix(accent2, accent, 0.35)),
                 "template": " {{ .CurrentDate | date .Format }} ", "properties": {"time_format": "15:04"}},
                {"type": "text", "style": "plain", "foreground": accent2, "template": " \u276f "}
            ]},
        ],
    }
    omp_path.write_text(json.dumps(omp, indent=2, ensure_ascii=True), encoding="utf-8")
    _patch_profile(Path.home() / "Documents" / "WindowsPowerShell" / "Microsoft.PowerShell_profile.ps1", omp_path)
    _patch_profile(Path.home() / "Documents" / "PowerShell" / "Microsoft.PowerShell_profile.ps1", omp_path)
    if log:
        log("Oh My Posh Prompt installiert (neue Terminal-Tabs zeigen ihn).")
    _install_fastfetch(theme, log)
    return True


FASTFETCH_CFG = {
    "$schema": "https://github.com/fastfetch-cli/fastfetch/raw/dev/doc/json_schema.json",
    "logo": {"type": "builtin", "source": "windows", "padding": {"top": 1, "left": 2, "right": 4, "bottom": 1},
             "color": {"1": "#35e0ff", "2": "#ff5bd0", "3": "#9b8cff", "4": "#ffffff"}},
    "display": {"separator": "  ›  ", "color": {"keys": "#ff5bd0", "title": "#ffffff", "separator": "#8c86c9", "output": "#ece8ff"},
                "key": {"width": 12}, "size": {"binary_prefix": False}},
    "modules": [
        "title", "separator",
        {"type": "os", "key": "OS", "keyColor": "#ff5bd0"}, {"type": "host", "key": "PC", "keyColor": "#ff5bd0"},
        {"type": "kernel", "key": "Kernel", "keyColor": "#35e0ff"}, {"type": "uptime", "key": "Uptime", "keyColor": "#35e0ff"},
        {"type": "shell", "key": "Shell", "keyColor": "#ff5bd0"}, {"type": "terminal", "key": "Terminal", "keyColor": "#ff5bd0"},
        {"type": "cpu", "key": "CPU", "keyColor": "#35e0ff"}, {"type": "gpu", "key": "GPU", "keyColor": "#35e0ff"},
        {"type": "memory", "key": "RAM", "keyColor": "#ff5bd0"}, {"type": "disk", "key": "Disk", "keyColor": "#ff5bd0"},
        "break", {"type": "colors", "symbol": "circle"},
    ],
}


def _patch_fastfetch(profile: Path, ff_exe: str):
    if not profile.parent.exists():
        return
    txt = profile.read_text(encoding="utf-8-sig", errors="replace") if profile.exists() else ""
    start, end = "# >>> Abyss's Desktop Overhaul: fastfetch >>>", "# <<< Abyss's Desktop Overhaul: fastfetch <<<"
    if start in txt and end in txt:
        a = txt.index(start); b = txt.index(end) + len(end)
        txt = (txt[:a] + txt[b:]).rstrip() + "\n"
    block = (start + "\n"
             "if ($Host.Name -eq 'ConsoleHost' -and $env:WT_SESSION) {\n"
             f"    $ffExe = '{ff_exe}'\n"
             "    if (Test-Path $ffExe) { & $ffExe --config \"$env:APPDATA\\fastfetch\\config.jsonc\" 2>$null }\n"
             "}\n" + end + "\n")
    profile.write_text(txt.rstrip() + "\n\n" + block, encoding="utf-8-sig")


def _install_fastfetch(theme: dict, log=None):
    cands = list((LOCAL / "Microsoft" / "WinGet" / "Packages").glob("Fastfetch*/fastfetch.exe"))
    if not cands:
        util.winget_install("Fastfetch-cli.Fastfetch", log=log)
        cands = list((LOCAL / "Microsoft" / "WinGet" / "Packages").glob("Fastfetch*/fastfetch.exe"))
    if not cands and shutil.which("fastfetch"):
        exe = shutil.which("fastfetch")
    elif cands:
        exe = str(cands[0])
    else:
        if log:
            log("Fastfetch nicht verfügbar – Banner übersprungen.")
        return False
    cfg_dir = util.ensure_dir(APPDATA / "fastfetch")
    cfg = json.loads(json.dumps(FASTFETCH_CFG).replace("#ff5bd0", theme["accent"]).replace("#35e0ff", theme["accent2"]))
    (cfg_dir / "config.jsonc").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    _patch_fastfetch(Path.home() / "Documents" / "WindowsPowerShell" / "Microsoft.PowerShell_profile.ps1", exe)
    _patch_fastfetch(Path.home() / "Documents" / "PowerShell" / "Microsoft.PowerShell_profile.ps1", exe)
    if log:
        log("Fastfetch-Banner installiert (erscheint in neuen Windows-Terminal-Tabs).")
    return True


# =========================================================================== Wallpaper Engine web wallpapers
def wallpaper(theme: dict, log=None):
    from . import wallpapers
    ok = wallpapers.install_all(log)
    if not ok and log:
        log("Wallpaper Engine nicht gefunden – Web-Wallpapers übersprungen.")
    return ok


# =========================================================================== Theme switcher shortcut + screensaver
def switcher_shortcut(log=None):
    rootp = Path(__file__).resolve().parent.parent
    target = rootp / "switcher.pyw"
    if not target.is_file():
        return False
    import sys as _sys
    pythonw = Path(_sys.executable).with_name("pythonw.exe")
    target_exe = pythonw if pythonw.exists() else Path(_sys.executable)
    lnk = Path.home() / "Desktop" / "Abyss Theme Switcher.lnk"
    ps = ("$ws = New-Object -ComObject WScript.Shell; "
          f"$l = $ws.CreateShortcut('{lnk}'); "
          f"$l.TargetPath = '{target_exe}'; "
          "$l.Arguments = '\"" + str(target) + "\"'; "
          f"$l.WorkingDirectory = '{rootp}'; "
          "$l.IconLocation = \"$env:SystemRoot\\System32\\shell32.dll,238\"; "
          "$l.Description = 'Abyss Theme Switcher - 12 Themes live wechseln'; $l.Save()")
    rc, out = util.run_ps(ps, timeout=30)
    if log:
        log("Desktop-Verknüpfung 'Abyss Theme Switcher': " + ("OK" if rc == 0 else out.strip()[:120]))
    return rc == 0


def screensaver(log=None):
    cs = util.ASSETS / "screensaver" / "AbyssVaporwave.cs"
    if not cs.is_file():
        return False
    out_dir = util.ensure_dir(util.DATA_DIR)
    scr = out_dir / "AbyssVaporwave.scr"
    csc = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET" / "Framework64" / "v4.0.30319" / "csc.exe"
    r = subprocess.run([str(csc), "/nologo", "/target:winexe", "/optimize+", f"/out:{scr}", "/r:System.dll", "/r:System.Drawing.dll", "/r:System.Windows.Forms.dll", str(cs)],
                       capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not scr.is_file():
        if log:
            log("Screensaver-Kompilierung fehlgeschlagen: " + (r.stdout + r.stderr)[-200:])
        return False
    key = r"Control Panel\Desktop"
    names = ["SCRNSAVE.EXE", "ScreenSaveActive", "ScreenSaveTimeOut", "ScreenSaverIsSecure"]
    bf = util.BACKUP_DIR / "screensaver.json"
    if not bf.exists():
        old = {}
        try:
            with winreg.OpenKey(HKCU, key) as k:
                for n in names:
                    try:
                        v, t = winreg.QueryValueEx(k, n); old[n] = {"value": v, "type": t}
                    except Exception:
                        old[n] = {"missing": True}
        except Exception:
            pass
        util.save_json(bf, old)
    with winreg.CreateKeyEx(HKCU, key, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "SCRNSAVE.EXE", 0, winreg.REG_SZ, str(scr))
        winreg.SetValueEx(k, "ScreenSaveActive", 0, winreg.REG_SZ, "1")
        winreg.SetValueEx(k, "ScreenSaveTimeOut", 0, winreg.REG_SZ, "600")
        winreg.SetValueEx(k, "ScreenSaverIsSecure", 0, winreg.REG_SZ, "0")
    if log:
        log("Vaporwave-Screensaver installiert (10 Min Inaktivität, Esc/Maus beendet).")
    return True


# =========================================================================== Files context menu + system cleanup
def files_integration(log=None):
    ps = "(Get-AppxPackage *Files* | Where-Object { $_.Name -eq 'Files' } | Select-Object -First 1).InstallLocation"
    r = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True)
    loc = (r.stdout or "").strip().splitlines()[-1].strip() if (r.stdout or "").strip() else ""
    exe = Path(loc) / "Files.exe" if loc else None
    if not exe or not exe.exists():
        if log:
            log("Files.exe nicht gefunden – 'In Files öffnen' übersprungen.")
        return False

    def delete_tree(path):
        try:
            with winreg.OpenKey(HKCU, path, 0, winreg.KEY_ALL_ACCESS) as k:
                while True:
                    try:
                        sub = winreg.EnumKey(k, 0)
                    except OSError:
                        break
                    delete_tree(path + "\\" + sub)
        except FileNotFoundError:
            return
        try:
            winreg.DeleteKey(HKCU, path)
        except OSError:
            pass

    for path, ph in [(r"Software\Classes\Directory\shell\OpenInFiles", "%1"),
                     (r"Software\Classes\Directory\Background\shell\OpenInFiles", "%V")]:
        delete_tree(path)
        with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "In Files öffnen")
            winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, f'"{exe}",0')
            winreg.SetValueEx(k, "Position", 0, winreg.REG_SZ, "Top")
        with winreg.CreateKeyEx(HKCU, path + r"\command", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, f'"{exe}" "{ph}"')
    if log:
        log("Kontextmenü 'In Files öffnen' registriert (Ordner + freie Fläche).")
    return True


def system_cleanup(log=None):
    adv = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
    clean = {"Start_IrisRecommendations": 0, "ShowRecommendedFilesInStart": 0, "ShowSyncProviderNotifications": 0,
             "ShowRecent": 0, "ShowFrequent": 0, "LaunchTo": 1, "ShowSecondsInSystemClock": 1}
    bf = util.BACKUP_DIR / "cleanup.json"
    if not bf.exists():
        old = {}
        for n in clean:
            try:
                with winreg.OpenKey(HKCU, adv) as k:
                    v, t = winreg.QueryValueEx(k, n)
                    old[n] = {"value": v, "type": t}
            except Exception:
                old[n] = {"missing": True}
        util.save_json(bf, old)
    done = 0
    for n, v in clean.items():
        try:
            with winreg.CreateKeyEx(HKCU, adv, 0, winreg.KEY_SET_VALUE) as k:
                winreg.SetValueEx(k, n, 0, winreg.REG_DWORD, v)
            done += 1
        except Exception:
            pass
    if log:
        log(f"System-Cleanup: {done}/{len(clean)} Einstellungen gesetzt (Start-Empfehlungen, Verlauf, Dieser PC).")
    return True


# =========================================================================== Spotify (Spicetify)
def _find_spicetify():
    cands = list((LOCAL / "Microsoft" / "WinGet" / "Packages").glob("Spicetify.Spicetify_*/spicetify.exe"))
    w = shutil.which("spicetify")
    if w:
        cands.append(Path(w))
    return cands[0] if cands else None


def spotify(theme: dict, log=None):
    exe = _find_spicetify()
    if not exe:
        ok, out = util.winget_install("Spicetify.Spicetify", log=log)
        exe = _find_spicetify()
        if not exe:
            raise RuntimeError("Spicetify konnte nicht installiert werden.\n" + out[-400:])
    cfg = APPDATA / "spicetify"
    tdir = util.ensure_dir(cfg / "Themes" / "VaporwaveSapphire")
    a, a2, g = theme["accent"][1:].upper(), theme["accent2"][1:].upper(), themes.rgb_to_hex(themes.glass_rgb(theme))[1:].upper()
    elev = themes.rgb_to_hex(themes.scale(themes.glass_rgb(theme), 0.86))[1:].upper()
    hi = themes.rgb_to_hex(themes.mix(themes.glass_rgb(theme), themes.hex_to_rgb(theme["accent2"]), 0.18))[1:].upper()
    text = theme["text"][1:].upper()
    muted = theme["muted"][1:].upper()
    color = f"""[base]
text = {text}
subtext = {muted}
main = {g}
main-elevated = {elev}
highlight = {hi}
highlight-elevated = {elev}
sidebar = {elev}
player = {elev}
card = {g}
shadow = 05030F
selected-row = {a}
button = {a}
button-active = {a2}
button-disabled = 5A4FA8
tab-active = {hi}
notification = {a2}
notification-error = FF5B7A
misc = {muted}
"""
    (tdir / "color.ini").write_text(color, encoding="utf-8")
    (tdir / "user.css").write_text(
        ":root { --border-radius: 10px; }\n"
        "::-webkit-scrollbar { width: 10px; height: 10px; }\n::-webkit-scrollbar-track { background: transparent; }\n"
        f"::-webkit-scrollbar-thumb {{ background: {theme['accent']}; border-radius: 8px; border: 2px solid #00000000; }}\n"
        f"::-webkit-scrollbar-thumb:hover {{ background: {theme['accent2']}; }}\n"
        f".x-progressBar-fillColor, .progress-bar__fg {{ background-color: {theme['accent']} !important; }}\n"
        ".main-card-card, .main-shelf-shelf { border-radius: 12px !important; }\n"
        "::selection { background: rgba(255,255,255,.35); color: #fff; }\n", encoding="utf-8")

    def run(*args, optional=False):
        r = subprocess.run([str(exe), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
        if r.returncode != 0 and not optional:
            raise RuntimeError(f"spicetify {' '.join(args)} failed: {(r.stdout + r.stderr)[-300:]}")

    run("backup", "apply", optional=True)
    run("config", "current_theme", "VaporwaveSapphire")
    run("config", "color_scheme", "base")
    run("config", "inject_css", "1")
    run("config", "replace_colors", "1")
    run("config", "overwrite_assets", "1")
    run("apply")
    if log:
        log("Spotify: Spicetify-Theme 'VaporwaveSapphire' angewendet (Spotify ggf. neu starten).")
    return True


# =========================================================================== Discord (Vencord)
VENCORD_CSS = string.Template("""/**
 * @name $name
 * @description Abyss's Desktop Overhaul theme for Discord (Vencord)
 * @author L0stInTheAbyss
 * @version 1.0.0
 */
.theme-dark, .theme-darker, .theme-midnight {
  --background-primary: $bg;
  --background-secondary: $bg2;
  --background-secondary-alt: $bg3;
  --background-tertiary: $elev;
  --background-accent: $elev2;
  --background-floating: $elev;
  --background-modifier-hover: $hover;
  --background-modifier-active: $hover;
  --background-modifier-selected: $sel;
  --background-modifier-accent: $line;
  --background-mentioned: $hover;
  --background-mentioned-hover: $sel;
  --channeltextarea-background: $elev;
  --channeltextarea-background-hover: $elev2;
  --text-normal: $text;
  --text-muted: $muted;
  --text-link: $a2;
  --header-primary: $heading;
  --header-secondary: $muted;
  --interactive-normal: $text;
  --interactive-hover: $heading;
  --interactive-active: $heading;
  --interactive-muted: $muted;
  --brand-260: $a2;
  --brand-360: $a;
  --brand-400: $a;
  --brand-460: $a;
  --brand-500: $a;
  --brand-560: $a;
  --brand-experiment: $a;
  --brand-experiment-260: $a2;
  --brand-experiment-360: $a;
  --brand-experiment-400: $a;
  --brand-experiment-500: $a;
  --brand-experiment-560: $a;
  --focus-primary: $a2;
  --info-positive-foreground: #5be8b0;
  --info-warning-foreground: #ffd27a;
  --info-danger-foreground: #ff6b8a;
  --scrollbar-thin-thumb: $a;
  --scrollbar-thin-track: transparent;
  --scrollbar-auto-thumb: $a;
  --scrollbar-auto-track: $bg2;
  --text-selection: $sel;
  --input-background: $elev;
}
body {
  background-image: radial-gradient(1100px 620px at 85% -10%, $glow_a, transparent 60%),
                    radial-gradient(900px 560px at -10% 110%, $glow_b, transparent 60%);
  background-attachment: fixed;
}
[class*="channelTextArea"] { border-radius: 10px !important; }
[class*="mentioned"] { border-left: 2px solid $a; }
""")


def discord(theme: dict, log=None):
    ven = APPDATA / "Vencord"
    tdir = util.ensure_dir(ven / "themes")
    g = themes.glass_rgb(theme)
    a_rgb, a2_rgb = themes.hex_to_rgb(theme["accent"]), themes.hex_to_rgb(theme["accent2"])
    white = (255, 255, 255)
    a = themes.hex_to_rgb(theme["accent"])
    a2 = themes.hex_to_rgb(theme["accent2"])
    light = theme.get("mode") == "light"
    if light:
        # pastel glass theme (e.g. Sakura Glass): blush-white panels, dark ink text, sky-blue & pink accents
        vals = dict(
            bg=themes.rgb_to_hex(themes.mix(white, a2, 0.10)),
            bg2=themes.rgb_to_hex(themes.mix(white, a2, 0.20)),
            bg3=themes.rgb_to_hex(themes.mix(white, a2, 0.30)),
            elev=themes.rgb_to_hex(themes.mix(white, a, 0.10)),
            elev2=themes.rgb_to_hex(themes.mix(white, a, 0.22)),
            hover=themes.rgba(a_rgb, 0.14), sel=themes.rgba(a2_rgb, 0.30), line=themes.rgba(a2_rgb, 0.30),
            heading=theme["text"],
            glow_a=themes.rgba(a2_rgb, 0.22), glow_b=themes.rgba(a_rgb, 0.16),
        )
    else:
        vals = dict(
            bg=themes.rgb_to_hex(themes.scale(g, 1.06)), bg2=themes.rgb_to_hex(themes.scale(g, 0.92)),
            bg3=themes.rgb_to_hex(themes.scale(g, 0.80)),
            elev=themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.08)), elev2=themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.16)),
            hover=themes.rgba(a_rgb, 0.12), sel=themes.rgba(a_rgb, 0.22), line=themes.rgba(a2_rgb, 0.18),
            heading="#ffffff",
            glow_a=themes.rgba(a_rgb, 0.10), glow_b=themes.rgba(a2_rgb, 0.09),
        )
    css = VENCORD_CSS.safe_substitute(
        name=theme["name"], text=theme["text"], muted=theme["muted"], a=theme["accent"], a2=theme["accent2"], **vals)
    theme_path = tdir / (theme["key"].replace("_", "-") + ".theme.css")
    theme_path.write_text(css, encoding="utf-8")
    settings = ven / "settings" / "settings.json"
    if settings.exists():
        bdir = util.ensure_dir(util.BACKUP_DIR / "vencord")
        if not (bdir / "settings.backup.json").exists():
            shutil.copy2(settings, bdir / "settings.backup.json")
        try:
            d = json.loads(settings.read_text(encoding="utf-8"))
        except Exception:
            d = {}
        enabled = d.get("enabledThemes") if isinstance(d.get("enabledThemes"), list) else []
        # keep only the newly written Abyss theme active among our generated themes
        generated = {"vaporwave-sapphire.theme.css", "lonely-winter.theme.css"} | {th["key"].replace("_", "-") + ".theme.css" for th in themes.THEMES}
        enabled = [n for n in enabled if n not in generated]
        enabled.append(theme_path.name)
        d["enabledThemes"] = enabled
        settings.write_text(json.dumps(d, indent=4, ensure_ascii=False), encoding="utf-8")
    if log:
        log(f"Discord/Vencord-Theme '{theme['name']}' geschrieben & aktiviert (in Discord Strg+R drücken).")
    return True


# =========================================================================== Lock screen
def lockscreen(theme: dict, log=None):
    asset = {"sakura_glass": "sakura-glass.png", "neon_tokyo_techwear": "misty-pines.png", "lonely_winter": "lonely-winter.png"}.get(theme["key"], "vaporwave-sapphire.png")
    src = util.ASSETS / "lockscreen" / asset
    dst_dir = util.ensure_dir(Path.home() / "Pictures" / "Lockscreen")
    dst = dst_dir / asset
    if src.is_file():
        shutil.copy2(src, dst)
    key = r"Software\Microsoft\Windows\CurrentVersion\PersonalizationCSP"
    bdir = util.ensure_dir(util.BACKUP_DIR / "lockscreen")
    bf = bdir / "csp.backup.json"
    if not bf.exists():
        old = {}
        try:
            with winreg.OpenKey(HKCU, key) as k:
                i = 0
                while True:
                    try:
                        n, v, _ = winreg.EnumValue(k, i); i += 1; old[n] = v
                    except OSError:
                        break
        except FileNotFoundError:
            pass
        util.save_json(bf, old)
    with winreg.CreateKeyEx(HKCU, key, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "LockScreenImageStatus", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(k, "LockScreenImagePath", 0, winreg.REG_SZ, str(dst))
        winreg.SetValueEx(k, "LockScreenImageUrl", 0, winreg.REG_SZ, str(dst))
    if log:
        log("Sperrbildschirm-Bild gesetzt (erscheint beim nächsten Sperren/Abmelden).")
    return True
