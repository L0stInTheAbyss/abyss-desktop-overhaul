"""Windows personalization (accent colour, dark/light mode, transparency) via HKCU."""
from __future__ import annotations

import ctypes
import winreg
from pathlib import Path

from . import themes, util

HKCU = winreg.HKEY_CURRENT_USER
KEYS = {
    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize": ["AppsUseLightTheme", "SystemUsesLightTheme", "EnableTransparency", "ColorPrevalence"],
    r"Software\Microsoft\Windows\DWM": ["AccentColor", "ColorizationColor", "ColorizationAfterglow", "EnableWindowColorization", "ColorizationColorBalance"],
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Accent": ["AccentColor", "AccentColorMenu", "StartColorMenu", "AccentPalette"],
    r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced": ["TaskbarAl", "TaskbarDa", "ShowTaskViewButton", "HideFileExt"],
}


def _get(path, name):
    try:
        with winreg.OpenKey(HKCU, path, 0, winreg.KEY_READ) as k:
            v, t = winreg.QueryValueEx(k, name)
            if isinstance(v, bytes):
                v = v.hex()
            return {"exists": True, "value": v, "type": t}
    except FileNotFoundError:
        return {"exists": False}
    except Exception as e:
        return {"exists": False, "error": str(e)}


def _set(path, name, value, typ=winreg.REG_DWORD):
    with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, typ, value)


def backup(log=None) -> Path:
    """Save the original values once (never overwritten by later installs)."""
    f = util.BACKUP_DIR / "registry.json"
    if not f.exists():
        snap = {p: {n: _get(p, n) for n in names} for p, names in KEYS.items()}
        util.save_json(f, snap)
        if log:
            log(f"Backup der Registry-Werte: {f}")
    return f


def apply(theme: dict, log=None):
    """Apply dark/light mode + accent colour + accent palette for a theme."""
    backup(log)
    dark = theme["mode"] == "dark"
    v = themes.accent_values(theme)
    light_flag = 0 if dark else 1
    for name, val in [("AppsUseLightTheme", light_flag), ("SystemUsesLightTheme", light_flag),
                      ("EnableTransparency", 1), ("ColorPrevalence", 0)]:
        _set(r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize", name, val)
    dwm = r"Software\Microsoft\Windows\DWM"
    _set(dwm, "AccentColor", v["accent_abgr"])
    _set(dwm, "ColorizationColor", v["accent_argb"])
    _set(dwm, "ColorizationAfterglow", v["accent_argb"])
    _set(dwm, "EnableWindowColorization", 1)
    _set(dwm, "ColorizationColorBalance", 89)
    acc = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Accent"
    _set(acc, "AccentColor", v["accent_abgr"])
    _set(acc, "AccentColorMenu", v["accent_abgr"])
    _set(acc, "StartColorMenu", v["start_abgr"])
    _set(acc, "AccentPalette", v["palette"], winreg.REG_BINARY)
    adv = r"Software\Microsoft\Windows\CurrentVersion\Explorer\Advanced"
    for name, val in [("TaskbarAl", 1), ("TaskbarDa", 0), ("ShowTaskViewButton", 0), ("HideFileExt", 0)]:
        try:
            _set(adv, name, val)
        except Exception:
            pass
    _broadcast(v["accent_argb"])
    if log:
        log(f"Windows-Akzent gesetzt: {theme['accent']} / {theme['accent2']} ({'dunkel' if dark else 'hell'}) – Wallpaper unverändert.")


def _broadcast(accent_argb):
    try:
        u = ctypes.windll.user32
        u.SendMessageTimeoutW(0xFFFF, 0x001A, 0, "ImmersiveColorSet", 2, 3000, None)
        u.SendMessageTimeoutW(0xFFFF, 0x0320, accent_argb, None, 2, 3000, None)
    except Exception:
        pass


def restore(log=None) -> bool:
    f = util.BACKUP_DIR / "registry.json"
    if not f.exists():
        if log:
            log("Kein Registry-Backup gefunden.")
        return False
    snap = util.load_json(f, {})
    for path, vals in snap.items():
        for name, info in vals.items():
            if not info.get("exists"):
                try:
                    with winreg.OpenKey(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
                        winreg.DeleteValue(k, name)
                except Exception:
                    pass
                continue
            typ, val = info["type"], info["value"]
            if typ == winreg.REG_BINARY and isinstance(val, str):
                val = bytes.fromhex(val)
            _set(path, name, val, typ)
    _broadcast(0)
    if log:
        log("Registry-Werte aus dem Backup wiederhergestellt.")
    return True
