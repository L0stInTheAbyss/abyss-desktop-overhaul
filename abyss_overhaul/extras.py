"""Optional extras: Windows Terminal + Oh My Posh, Spotify (Spicetify), Discord (Vencord theme),
lock screen (synthwave image + CSP), and a synthesized Vaporwave sound scheme."""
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
  --header-primary: #ffffff;
  --header-secondary: $muted;
  --interactive-normal: $text;
  --interactive-hover: #ffffff;
  --interactive-active: #ffffff;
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
    css = VENCORD_CSS.safe_substitute(
        name="Vaporwave Sapphire" if theme["key"] == "vaporwave_sapphire" else theme["name"],
        bg=themes.rgb_to_hex(themes.scale(g, 1.06)), bg2=themes.rgb_to_hex(themes.scale(g, 0.92)), bg3=themes.rgb_to_hex(themes.scale(g, 0.80)),
        elev=themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.08)), elev2=themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.16)),
        hover=themes.rgba(a_rgb, 0.12), sel=themes.rgba(a_rgb, 0.22), line=themes.rgba(a2_rgb, 0.18),
        text=theme["text"], muted=theme["muted"], a=theme["accent"], a2=theme["accent2"],
        glow_a=themes.rgba(a_rgb, 0.10), glow_b=themes.rgba(a2_rgb, 0.09))
    theme_path = tdir / "vaporwave-sapphire.theme.css"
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
        if theme_path.name not in enabled:
            enabled.append(theme_path.name)
        d["enabledThemes"] = enabled
        settings.write_text(json.dumps(d, indent=4, ensure_ascii=False), encoding="utf-8")
    if log:
        log("Discord/Vencord-Theme geschrieben & aktiviert (in Discord Strg+R drücken).")
    return True


# =========================================================================== Lock screen
def lockscreen(theme: dict, log=None):
    src = util.ASSETS / "lockscreen" / "vaporwave-sapphire.png"
    dst_dir = util.ensure_dir(Path.home() / "Pictures" / "Lockscreen")
    dst = dst_dir / "vaporwave-sapphire.png"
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


# =========================================================================== Sound scheme
def _wav(notes, total, peak=0.62, sr=44100):
    n = int(total * sr)
    buf = [0.0] * n
    for (freq, start, dur, amp, kind) in notes:
        i0 = int(start * sr); m = int(dur * sr)
        for k in range(m):
            t = k / sr
            if kind == "bell":
                env = min(1.0, t / 0.004) * math.exp(-5.5 * t / dur)
                s = (math.sin(2 * math.pi * freq * t) + 0.38 * math.sin(2 * math.pi * freq * 2.01 * t) * math.exp(-2.0 * t / dur)
                     + 0.16 * math.sin(2 * math.pi * freq * 3.02 * t) * math.exp(-3.5 * t / dur))
            elif kind == "soft":
                env = min(1.0, t / 0.01) * math.exp(-3.2 * t / dur)
                s = math.sin(2 * math.pi * freq * t) + 0.22 * math.sin(2 * math.pi * freq * 2 * t) + 0.08 * math.sin(2 * math.pi * freq * 3 * t)
            elif kind == "down":
                env = min(1.0, t / 0.008) * math.exp(-4.5 * t / dur)
                s = math.sin(2 * math.pi * freq * t) + 0.12 * math.sin(2 * math.pi * freq * 1.5 * t)
            else:
                env = min(1.0, t / 0.008) * math.exp(-3.4 * t / dur)
                s = (math.sin(2 * math.pi * freq * t) + 0.30 * math.sin(2 * math.pi * freq * 2 * t) * math.exp(-1.5 * t / dur)
                     + 0.10 * math.sin(2 * math.pi * freq * 3 * t))
            if i0 + k < n:
                buf[i0 + k] += s * env * amp
    mx = max(1e-9, max(abs(v) for v in buf)); gain = peak / mx
    frames = bytearray(); fade = int(0.03 * sr)
    for i, v in enumerate(buf):
        v *= gain
        if i > n - fade:
            v *= (n - i) / fade
        frames += struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32000))
    return frames


def sounds(theme: dict, log=None):
    out = util.ensure_dir(util.DATA_DIR / "Sounds")
    A4, Cs5, E5, A5, B5, C6, D5, E6, G5, G6, F4 = 440.0, 554.37, 659.25, 880.0, 987.77, 1046.5, 587.33, 1318.51, 783.99, 1567.98, 349.23
    defs = {
        "logon.wav": ([(A4, 0, .7, .55, "pluck"), (Cs5, .13, .7, .55, "pluck"), (E5, .26, .75, .58, "pluck"), (A5, .40, 1.05, .72, "bell"), (E6, .58, .85, .30, "bell"), (A5, .66, 1.1, .22, "soft")], 1.95),
        "unlock.wav": ([(E5, 0, .45, .55, "bell"), (A5, .11, .75, .65, "bell"), (E6, .22, .5, .18, "bell")], 1.0),
        "notify.wav": ([(B5, 0, .30, .55, "bell"), (E6, .09, .5, .62, "bell")], 0.65),
        "minimize.wav": ([(G5, 0, .16, .5, "down"), (D5, .06, .20, .5, "down")], 0.30),
        "maximize.wav": ([(D5, 0, .16, .5, "down"), (G5, .06, .22, .5, "down")], 0.32),
        "restore_up.wav": ([(D5, 0, .13, .45, "down"), (G5, .05, .13, .45, "down"), (B5, .10, .22, .5, "down")], 0.36),
        "restore_down.wav": ([(B5, 0, .13, .45, "down"), (G5, .05, .13, .45, "down"), (D5, .10, .22, .5, "down")], 0.36),
        "error.wav": ([(A4 * .9, 0, .30, .6, "down"), (F4, .16, .42, .6, "down")], 0.62),
        "info.wav": ([(C6, 0, .35, .5, "bell"), (G6, .10, .35, .32, "bell")], 0.50),
        "alert.wav": ([(E5, 0, .28, .55, "bell"), (B5, .13, .42, .55, "bell")], 0.58),
        "connect.wav": ([(C6, 0, .14, .45, "down"), (G6, .07, .24, .45, "down")], 0.34),
        "disconnect.wav": ([(G6, 0, .14, .42, "down"), (C6, .07, .24, .42, "down")], 0.34),
    }
    for name, (notes, total) in defs.items():
        frames = _wav(notes, total)
        target = out / name
        tmp = out / (name + ".tmp")
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(44100)
            w.writeframes(frames)
        try:
            os.replace(tmp, target)
        except OSError:
            # target may be memory-mapped by Windows (truncate via O_TRUNC fails) -> overwrite in place
            raw = tmp.read_bytes()
            with open(target, "r+b") as f:
                f.seek(0); f.write(raw); f.truncate()
            tmp.unlink(missing_ok=True)
    base = r"AppEvents\Schemes\Apps\.Default"
    # Only events that are clearly tied to an explicit user/session action. (Open/Close, notification
    # and system beep events fire in the background and caused random blips, so they stay at Windows defaults.)
    assign = {"WindowsLogon": "logon.wav", "WindowsUnlock": "unlock.wav",
              "Minimize": "minimize.wav", "Maximize": "maximize.wav"}
    bf = util.BACKUP_DIR / "sounds.json"
    if not bf.exists():
        old = {}
        for ev in assign:
            try:
                with winreg.OpenKey(HKCU, base + "\\" + ev + "\\.Current") as k:
                    v, t = winreg.QueryValueEx(k, "")
                    old[ev] = {"value": v, "type": t}
            except Exception:
                old[ev] = {"missing": True}
        util.save_json(bf, old)
    for ev, fn in assign.items():
        with winreg.CreateKeyEx(HKCU, base + "\\" + ev + "\\.Current", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_EXPAND_SZ, str(out / fn))
    if log:
        log("Sound-Scheme gesetzt (Anmelden, Entsperren, Minimieren, Maximieren).")
    return True
