"""YASB (Yet Another Status Bar) - top bar with widgets, styled per theme."""
from __future__ import annotations

import shutil
import string
import subprocess
import time
from pathlib import Path

from . import themes, util

CONFIG_DIR = Path.home() / ".config" / "yasb"
CONFIG_YAML = CONFIG_DIR / "config.yaml"
STYLES_CSS = CONFIG_DIR / "styles.css"


def find_yasb():
    for base in (Path(r"C:\Program Files\YASB"), Path.home() / "AppData" / "Local" / "Programs" / "YASB"):
        if (base / "yasb.exe").is_file():
            return base / "yasb.exe"
    return None


def find_yasbc():
    exe = find_yasb()
    if exe and (exe.parent / "yasbc.exe").is_file():
        return exe.parent / "yasbc.exe"
    return None


def render_styles(theme: dict) -> str:
    tmpl = (util.ASSETS / "yasb" / "styles.css.tmpl").read_text(encoding="utf-8")
    v = themes.yasb_vars(theme)
    v["theme_name"] = f"{theme['name']} ({theme['id']})"
    return string.Template(tmpl).safe_substitute(v)


def config_yaml_text() -> str:
    from . import sortier
    txt = (util.ASSETS / "yasb" / "config.yaml").read_text(encoding="utf-8")
    # absolute path of the installed Sortier-Tools script, YAML double-quoted (backslashes escaped)
    script = str(sortier.SCRIPT).replace("\\", "\\\\")
    return txt.replace("__SORTIER_SCRIPT__", script)


def backup(log=None):
    if CONFIG_YAML.exists() or STYLES_CSS.exists():
        b = util.ensure_dir(util.BACKUP_DIR / "yasb")
        for p in (CONFIG_YAML, STYLES_CSS):
            dst = b / p.name
            if p.exists() and not dst.exists():
                shutil.copy2(p, dst)
        if log:
            log(f"YASB-Konfiguration gesichert: {b}")


def install(theme: dict, log=None, autostart=True, start=True):
    exe = find_yasb()
    if not exe:
        ok, out = util.winget_install("AmN.yasb", log=log)
        if not ok:
            raise RuntimeError("YASB konnte nicht installiert werden (winget AmN.yasb).\n" + out[-800:])
        exe = find_yasb()
        if not exe:
            raise RuntimeError("YASB wurde installiert, aber yasb.exe nicht gefunden.")
        log and log(f"YASB installiert: {exe}")
    backup(log)
    util.ensure_dir(CONFIG_DIR)
    CONFIG_YAML.write_text(config_yaml_text(), encoding="utf-8")
    STYLES_CSS.write_text(render_styles(theme), encoding="utf-8")
    if log:
        log(f"YASB-Theme geschrieben: {theme['name']} -> {STYLES_CSS}")
    if not autostart:
        pass
    if autostart:
        yc = find_yasbc()
        if yc:
            rc, out = util.run([str(yc), "enable-autostart"], timeout=30)
            if log:
                log("YASB-Autostart: " + ("OK" if rc == 0 else out.strip()[:120]))
    if start:
        restart(exe, log)


def restart(exe: Path, log=None):
    try:
        subprocess.run(["taskkill", "/IM", "yasb.exe", "/F"], capture_output=True, timeout=15)
    except Exception:
        pass
    time.sleep(1.0)
    try:
        subprocess.Popen([str(exe)], cwd=str(exe.parent), creationflags=0x00000008 | 0x00000200,  # DETACHED | NEW_PROCESS_GROUP
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
        time.sleep(3.0)
        if log:
            log("YASB (neu) gestartet – Bar erscheint oben am Desktop.")
    except Exception as e:
        if log:
            log(f"YASB-Start fehlgeschlagen: {e}")


def restore(log=None):
    b = util.BACKUP_DIR / "yasb"
    if not b.exists():
        return False
    util.ensure_dir(CONFIG_DIR)
    for p in (CONFIG_YAML, STYLES_CSS):
        src = b / p.name
        if src.exists():
            shutil.copy2(src, p)
    exe = find_yasb()
    if exe:
        restart(exe, log)
    if log:
        log("YASB-Konfiguration aus Backup wiederhergestellt.")
    return True
