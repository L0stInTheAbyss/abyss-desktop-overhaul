#!/usr/bin/env python3
"""Build 12 cursor sets (.cur with PNG payload) - one per theme - into abyss_overhaul/assets/cursors/<key>/."""
from __future__ import annotations

import io
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from abyss_overhaul import themes  # noqa: E402

S = 48
WHITE = (255, 255, 255, 255)


def hexc(h, a=255):
    r, g, b = themes.hex_to_rgb(h)
    return (r, g, b, a)


def canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def arrow(d, PINK, CYAN, ox=0, oy=0, fill=None):
    fill = fill or PINK
    pts = [(5, 4), (5, 35), (13, 28), (19, 42), (25, 39.5), (19, 26), (30, 26)]
    pts = [(x + ox, y + oy) for x, y in pts]
    d.line(pts + [pts[0]], fill=CYAN, width=9, joint="curve")
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=WHITE, width=3, joint="curve")
    d.line([(8, 9), (8, 27), (15, 21)], fill=(255, 230, 248, 255), width=2)


def arrow_no(d, P, C):
    arrow(d, P, C, fill=(150, 120, 180, 255))
    d.ellipse((22, 22, 46, 46), fill=(30, 16, 60, 235), outline=P, width=3)
    d.line((28, 28, 40, 40), fill=P, width=4)


def arrow_wait(d, P, C):
    arrow(d, P, C)
    d.ellipse((28, 28, 46, 46), fill=(18, 14, 63, 240), outline=C, width=3)
    d.arc((31, 31, 43, 43), 40, 300, fill=P, width=3)


def arrow_help(d, P, C):
    arrow(d, P, C)
    d.ellipse((26, 26, 46, 46), fill=(18, 14, 63, 240), outline=WHITE, width=2)
    d.text((33, 29), "?", fill=P)


def hand(d, P, C):
    d.rounded_rectangle((15, 21, 35, 42), radius=7, fill=P, outline=WHITE, width=3)
    for x, top in [(16, 9), (21, 5), (26, 6), (31, 9)]:
        d.rounded_rectangle((x, top, x + 4, 27), radius=2, fill=P, outline=WHITE, width=3)
    d.line([(15, 28), (8, 21), (5, 25), (15, 36)], fill=WHITE, width=3, joint="curve")
    d.line((17, 12, 17, 24), fill=(255, 230, 248, 255), width=1)


def ibeam(d, P, C):
    for w, col in ((9, C), (5, WHITE), (2, P)):
        d.line((24, 7, 24, 41), fill=col, width=w)
    for y in (8, 40):
        for w, col in ((8, C), (4, WHITE), (2, P)):
            d.line((18, y, 30, y), fill=col, width=w)


def crosshair(d, P, C):
    d.line((24, 6, 24, 42), fill=C, width=6)
    d.line((6, 24, 42, 24), fill=C, width=6)
    d.line((24, 8, 24, 40), fill=WHITE, width=3)
    d.line((8, 24, 40, 24), fill=WHITE, width=3)
    d.ellipse((17, 17, 31, 31), outline=P, width=3, fill=(20, 14, 66, 90))


def dbl_arrow(d, a, b, P, C):
    d.line((a, b), fill=C, width=11)
    d.line((a, b), fill=WHITE, width=6)
    d.line((a, b), fill=P, width=3)

    def head(tip, prev):
        tx, ty = tip
        px, py = prev
        dx, dy = tx - px, ty - py
        L = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        p1 = (tx - ux * 10 + nx * 8, ty - uy * 10 + ny * 8)
        p2 = (tx - ux * 10 - nx * 8, ty - uy * 10 - ny * 8)
        tri = [tip, p1, p2]
        d.line(tri + [tip], fill=C, width=8, joint="curve")
        d.polygon(tri, fill=P)
        d.line(tri + [tip], fill=WHITE, width=2, joint="curve")

    head(a, b)
    head(b, a)


def size_we(d, P, C): dbl_arrow(d, (7, 24), (41, 24), P, C)
def size_ns(d, P, C): dbl_arrow(d, (24, 7), (24, 41), P, C)
def size_nwse(d, P, C): dbl_arrow(d, (9, 9), (39, 39), P, C)
def size_nesw(d, P, C): dbl_arrow(d, (39, 9), (9, 39), P, C)


def size_all(d, P, C):
    dbl_arrow(d, (24, 9), (24, 39), P, C)
    dbl_arrow(d, (9, 24), (39, 24), P, C)


def up_arrow(d, P, C):
    dbl_arrow(d, (24, 7), (24, 25), P, C)
    d.polygon([(24, 31), (14, 22), (34, 22)], fill=P, outline=WHITE)


def pen(d, P, C):
    for w, col in ((11, C), (7, WHITE), (3, P)):
        d.line((14, 36, 36, 10), fill=col, width=w)
    d.polygon([(8, 42), (12, 32), (18, 38)], fill=WHITE, outline=C)
    d.ellipse((33, 6, 41, 14), fill=P, outline=WHITE)


def wait(d, P, C):
    d.ellipse((6, 6, 42, 42), outline=C, width=7)
    d.ellipse((8, 8, 40, 40), outline=WHITE, width=3)
    d.arc((8, 8, 40, 40), 30, 250, fill=P, width=5)
    d.ellipse((20, 20, 28, 28), fill=P, outline=WHITE)


CURSORS = {
    "Arrow": (lambda d, P, C: arrow(d, P, C), (5, 4)),
    "Help": (lambda d, P, C: arrow_help(d, P, C), (5, 4)),
    "AppStarting": (lambda d, P, C: arrow_wait(d, P, C), (5, 4)),
    "Wait": (lambda d, P, C: wait(d, P, C), (24, 24)),
    "Crosshair": (lambda d, P, C: crosshair(d, P, C), (24, 24)),
    "IBeam": (lambda d, P, C: ibeam(d, P, C), (24, 24)),
    "NWPen": (lambda d, P, C: pen(d, P, C), (10, 40)),
    "No": (lambda d, P, C: arrow_no(d, P, C), (5, 4)),
    "SizeNS": (lambda d, P, C: size_ns(d, P, C), (24, 24)),
    "SizeWE": (lambda d, P, C: size_we(d, P, C), (24, 24)),
    "SizeNWSE": (lambda d, P, C: size_nwse(d, P, C), (24, 24)),
    "SizeNESW": (lambda d, P, C: size_nesw(d, P, C), (24, 24)),
    "SizeAll": (lambda d, P, C: size_all(d, P, C), (24, 24)),
    "UpArrow": (lambda d, P, C: up_arrow(d, P, C), (24, 7)),
    "Hand": (lambda d, P, C: hand(d, P, C), (18, 6)),
}


def make_cur(img: Image.Image, hotspot):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    data = buf.getvalue()
    w, h = img.size
    header = struct.pack("<HHH", 0, 2, 1)
    entry = struct.pack("<BBBBHHII", w % 256, h % 256, 0, 0, hotspot[0], hotspot[1], len(data), 6 + 16)
    return header + entry + data


def build_theme(t: dict, out_root: Path):
    P = hexc(t["accent"])
    C = hexc(t["accent2"])
    out = out_root / t["key"]
    out.mkdir(parents=True, exist_ok=True)
    for name, (fn, hot) in CURSORS.items():
        img = canvas()
        fn(ImageDraw.Draw(img), P, C)
        glow = canvas()
        fn(ImageDraw.Draw(glow), P, C)
        glow = glow.filter(ImageFilter.GaussianBlur(1.6))
        base = Image.alpha_composite(glow, img)
        (out / f"{name}.cur").write_bytes(make_cur(base, hot))
    return len(CURSORS)


def main():
    out = ROOT / "abyss_overhaul" / "assets" / "cursors"
    total = 0
    for t in themes.THEMES:
        total += build_theme(t, out)
        print("cursors:", t["key"])
    print("done:", total, "files")


if __name__ == "__main__":
    main()
