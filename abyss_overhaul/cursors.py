"""Vaporwave Sapphire cursor sets (pink/cyan neon .cur files) per theme."""
from __future__ import annotations

import ctypes
import shutil
import winreg
from pathlib import Path

from . import util

HKCU = winreg.HKEY_CURRENT_USER
CURSOR_KEY = r"Control Panel\Cursors"
MAP = {
    "Arrow": "Arrow", "Help": "Help", "AppStarting": "AppStarting", "Wait": "Wait", "Crosshair": "Crosshair",
    "IBeam": "IBeam", "NWPen": "NWPen", "No": "No", "SizeNS": "SizeNS", "SizeWE": "SizeWE",
    "SizeNWSE": "SizeNWSE", "SizeNESW": "SizeNESW", "SizeAll": "SizeAll", "UpArrow": "UpArrow",
    "Hand": "Hand", "Link": "Hand", "Pin": "Hand", "Person": "Hand",
}


def target_dir(theme: dict) -> Path:
    return util.DATA_DIR / "Cursors" / theme["key"]


def backup(log=None):
    f = util.BACKUP_DIR / "cursors.json"
    if not f.exists():
        snap = {}
        try:
            with winreg.OpenKey(HKCU, CURSOR_KEY, 0, winreg.KEY_READ) as k:
                i = 0
                while True:
                    try:
                        n, v, _ = winreg.EnumValue(k, i)
                        i += 1
                        snap[n] = v
                    except OSError:
                        break
        except FileNotFoundError:
            pass
        util.save_json(f, snap)
        if log:
            log("Alte Cursor-Konfiguration gesichert.")


def _apply_live():
    try:
        u = ctypes.windll.user32
        u.SystemParametersInfoW.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint]
        u.SystemParametersInfoW.restype = ctypes.c_int
        u.SystemParametersInfoW(0x0057, 0, None, 0)   # SPI_SETCURSORS (live)
        u.SystemParametersInfoW(0x0057, 0, None, 2)   # persist (no broadcast)
    except Exception:
        pass


def install(theme: dict, log=None):
    src = util.ASSETS / "cursors" / theme["key"]
    if not src.is_dir() or not any(src.glob("*.cur")):
        if log:
            log(f"Kein Cursor-Set für {theme['key']} vorhanden – übersprungen.")
        return False
    backup(log)
    dst = util.ensure_dir(target_dir(theme))
    for f in src.glob("*.cur"):
        shutil.copy2(f, dst / f.name)
    with winreg.CreateKeyEx(HKCU, CURSOR_KEY, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "Vaporwave - " + theme["name"])
        for reg_name, fname in MAP.items():
            p = dst / f"{fname}.cur"
            if p.exists():
                winreg.SetValueEx(k, reg_name, 0, winreg.REG_SZ, str(p))
        winreg.SetValueEx(k, "Scheme Source", 0, winreg.REG_DWORD, 0)
    _apply_live()
    if log:
        log(f"Cursor-Set '{theme['name']}' aktiviert ({len(list(dst.glob('*.cur')))} Dateien).")
    return True


def restore(log=None):
    f = util.BACKUP_DIR / "cursors.json"
    if not f.exists():
        return False
    snap = util.load_json(f, {})
    with winreg.CreateKeyEx(HKCU, CURSOR_KEY, 0, winreg.KEY_SET_VALUE) as k:
        for n, v in snap.items():
            typ = winreg.REG_DWORD if isinstance(v, int) else winreg.REG_SZ
            winreg.SetValueEx(k, n, 0, typ, v)
    _apply_live()
    if log:
        log("Cursor aus Backup wiederhergestellt.")
    return True
