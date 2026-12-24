#!/usr/bin/env python3
"""A Lonely Winter desktop icon pack (per-user, reversible via backup/icons.json).

Generates .ico files in %LOCALAPPDATA%\\AbyssDesktopOverhaul\\Icons and registers them for
This PC, Recycle Bin (empty/full), Documents, Downloads, Music, Pictures, Videos, Network and
Control Panel under HKCU\\Software\\Classes\\CLSID\\{...}\\DefaultIcon.
"""
from __future__ import annotations

import ctypes
import json
import os
import sys
import winreg
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(os.environ["LOCALAPPDATA"]) / "AbyssDesktopOverhaul" / "Icons"
BK = Path(os.environ["LOCALAPPDATA"]) / "AbyssDesktopOverhaul" / "backup" / "icons.json"
S = 256
PINK = (182, 213, 241, 255)
CYAN = (141, 191, 232, 255)
INDIGO = (11, 29, 46, 255)
PALE = (232, 244, 255, 255)
WHITE = (255, 255, 255, 255)
WARM = (255, 228, 190, 255)
MINT = (168, 214, 240, 255)

FOLDERS = {
    "documents": "{450D8FBA-AD25-11D0-98A8-0800361B1103}",
    "downloads": "{374DE290-123F-4565-9164-39C4925E467B}",
    "music": "{4BD8D571-6D19-48D3-BE97-422220080E43}",
    "pictures": "{0E5CBF21-D15F-11D0-8301-00AA005B4383}",
    "videos": "{18989B1D-99B5-455B-841C-AB7C74E4DDFC}",
    "network": "{F02C1A0D-BE21-4350-88B0-7367FC96EF3C}",
    "control": "{5399E694-6CE5-4D6C-8FCE-1D8870FDCBA0}",
}
PC = "{20D04FE0-3AEA-1069-A2D8-08002B30309D}"
BIN = "{645FF040-5081-101B-9F08-00AA002F954E}"


def canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def grad(w, h, c1=PINK, c2=CYAN):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for x in range(w):
        t = x / max(1, w - 1)
        c = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
        for y in range(h):
            px[x, y] = c
    return im


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    p = OUT / name
    im.save(p, format="ICO", sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    return p


def pc_icon():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((22, 44, 234, 178), radius=20, fill=INDIGO, outline=PINK, width=8)
    mask = Image.new("L", (168, 98), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 167, 97), radius=10, fill=255)
    im.paste(grad(168, 98), (44, 62), mask)
    d.rounded_rectangle((44, 62, 212, 160), radius=10, outline=CYAN, width=4)
    d.rounded_rectangle((104, 178, 152, 202), radius=4, fill=CYAN)
    d.rounded_rectangle((64, 202, 192, 220), radius=9, fill=INDIGO, outline=CYAN, width=5)
    d.polygon([(196, 70), (203, 86), (219, 93), (203, 100), (196, 116), (189, 100), (173, 93), (189, 86)], fill=(255, 246, 191, 255))
    return im


def bin_icon(full=False):
    im = canvas(); d = ImageDraw.Draw(im)
    if full:
        for (x, y, r) in [(96, 70, 26), (150, 60, 22), (128, 44, 20), (180, 82, 16)]:
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 150, 210, 255), outline=WHITE)
    d.rounded_rectangle((78, 40, 178, 64), radius=10, fill=PINK, outline=WHITE, width=5)
    d.rounded_rectangle((112, 24, 144, 44), radius=8, fill=PINK, outline=WHITE, width=5)
    body = [(64, 72), (192, 72), (176, 226), (80, 226)]
    d.polygon(body, fill=INDIGO)
    d.line(body + [body[0]], fill=CYAN, width=8, joint="curve")
    for x in (100, 128, 156):
        d.line((x, 96, x, 204), fill=PINK if full else CYAN, width=8)
    if full:
        d.polygon([(128, 120), (152, 150), (128, 190), (104, 150)], fill=(255, 150, 210, 255), outline=WHITE)
    return im


def folder_base():
    im = canvas(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((18, 58, 238, 222), radius=22, fill=INDIGO)
    d.polygon([(18, 92), (50, 44), (128, 44), (150, 70), (238, 70), (238, 96)], fill=PINK)
    d.rounded_rectangle((18, 70, 238, 222), radius=22, outline=CYAN, width=7)
    return im, d


def folder_icon(kind):
    im, d = folder_base()
    c = PINK
    if kind == "documents":
        d.rounded_rectangle((82, 92, 174, 194), radius=8, fill=PALE)
        for y in (114, 134, 154, 174):
            d.line((98, y, 158 if y != 174 else 138, y), fill=INDIGO, width=9)
    elif kind == "downloads":
        d.line((128, 92, 128, 166), fill=CYAN, width=18)
        d.polygon([(90, 150), (166, 150), (128, 198)], fill=CYAN)
        d.line((88, 204, 168, 204), fill=PINK, width=12)
    elif kind == "music":
        d.ellipse((74, 154, 114, 194), fill=MINT)
        d.ellipse((146, 136, 186, 176), fill=PINK)
        d.line((108, 174, 108, 104), fill=MINT, width=12)
        d.line((180, 156, 180, 86), fill=PINK, width=12)
        d.polygon([(108, 92), (180, 74), (180, 100), (108, 118)], fill=WARM)
    elif kind == "pictures":
        d.rounded_rectangle((66, 92, 190, 190), radius=10, fill=PALE)
        d.polygon([(74, 184), (116, 132), (146, 168), (164, 148), (184, 184)], fill=INDIGO)
        d.ellipse((152, 104, 176, 128), fill=WARM)
    elif kind == "videos":
        d.rounded_rectangle((64, 96, 192, 188), radius=14, fill=PALE)
        d.polygon([(112, 118), (112, 166), (158, 142)], fill=PINK)
        for x in (84, 170):
            d.rounded_rectangle((x - 6, 104, x + 6, 180), radius=4, fill=INDIGO)
    elif kind == "network":
        d.ellipse((78, 88, 178, 188), outline=CYAN, width=9)
        d.ellipse((98, 88, 158, 188), outline=PINK, width=7)
        d.line((78, 138, 178, 138), fill=CYAN, width=8)
        d.line((128, 88, 128, 188), fill=PINK, width=7)
    elif kind == "control":
        d.ellipse((74, 84, 182, 192), outline=CYAN, width=10)
        d.pieslice((96, 106, 160, 170), 200, 340, fill=PINK)
        d.line((128, 138, 164, 108), fill=PALE, width=10)
        d.ellipse((120, 130, 136, 146), fill=PALE)
    return im


def register():
    HKCU = winreg.HKEY_CURRENT_USER
    old = json.loads(BK.read_text(encoding="utf-8")) if BK.exists() else {}
    items = [
        (r"Software\Classes\CLSID" + "\\" + PC + r"\DefaultIcon", {"": f'"{pcs}",0'}),
        (r"Software\Classes\CLSID" + "\\" + BIN + r"\DefaultIcon", {"": f'"{re_empty}",0', "Empty": f'"{re_empty}",0', "Full": f'"{re_full}",0'}),
    ]
    for kind, guid in FOLDERS.items():
        items.append((r"Software\Classes\CLSID" + "\\" + guid + r"\DefaultIcon", {"": f'"{icons[kind]}",0'}))
    for path, vals in items:
        for name, val in vals.items():
            key_id = path + "|" + name
            if key_id not in old:
                try:
                    with winreg.OpenKey(HKCU, path) as k:
                        v, t = winreg.QueryValueEx(k, name)
                        old[key_id] = {"value": v, "type": t}
                except FileNotFoundError:
                    old[key_id] = {"missing": True}
        with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
            for name, val in vals.items():
                winreg.SetValueEx(k, name, 0, winreg.REG_SZ, val)
    BK.parent.mkdir(parents=True, exist_ok=True)
    BK.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        ctypes.windll.shell32.SHChangeNotify(0x08000000, 0, None, None)
    except Exception:
        pass


def main():
    global pcs, re_empty, re_full, icons
    pcs = save(pc_icon(), "this_pc.ico")
    re_empty = save(bin_icon(False), "recycle_empty.ico")
    re_full = save(bin_icon(True), "recycle_full.ico")
    icons = {k: save(folder_icon(k), f"folder_{k}.ico") for k in FOLDERS}
    register()
    print(f"icon pack: {3 + len(icons)} icons generated + registered (This PC, Recycle Bin, {', '.join(FOLDERS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
