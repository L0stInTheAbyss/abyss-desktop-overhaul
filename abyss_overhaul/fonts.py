"""Steelar display font (1001fonts, free for personal use) - per-user install."""
from __future__ import annotations

import ctypes
import os
import winreg
import zipfile
from pathlib import Path

from . import util

FONT_URL = "https://www.1001fonts.com/download/steelar.zip"
FONT_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Microsoft" / "Windows" / "Fonts"
FONT_DST = FONT_DIR / "Steelar.otf"


def installed() -> bool:
    return FONT_DST.is_file()


def install(log=None) -> bool:
    if not installed():
        try:
            zpath = util.ensure_dir(util.DATA_DIR / "tmp") / "steelar.zip"
            util.download(FONT_URL, zpath, timeout=60)
            util.ensure_dir(FONT_DIR)
            with zipfile.ZipFile(zpath) as z:
                otf = next((n for n in z.namelist() if n.lower().endswith(".otf")), None)
                if not otf:
                    raise RuntimeError("keine OTF in steelar.zip")
                with z.open(otf) as src, open(FONT_DST, "wb") as dst:
                    dst.write(src.read())
        except Exception as e:
            if log:
                log(f"Steelar-Schrift konnte nicht geladen werden ({e}) – Fallback auf Segoe UI Variable.")
            return False
    try:
        with winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows NT\CurrentVersion\Fonts", 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "Steelar (OpenType)", 0, winreg.REG_SZ, str(FONT_DST))
        ctypes.windll.user32.SendMessageTimeoutW(0xFFFF, 0x001D, 0, 0, 2, 2000, None)  # WM_FONTCHANGE
    except Exception:
        pass
    if log:
        log("Steelar-Schrift installiert (per-user, Free for personal use – Maknastudio).")
    return True
