#!/usr/bin/env python3
"""Render Misty Pines artwork (preview + lock screen) and install the animated Wallpaper Engine project."""
from __future__ import annotations

import json
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "abyss_overhaul" / "assets"
WE_PROJECT = ASSETS / "wallpaper_engine" / "misty_pines"


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def grad_rows(W, H, stops):
    im = Image.new("RGB", (1, H))
    px = im.load()
    for y in range(H):
        t = y / max(1, H - 1)
        for i in range(len(stops) - 1):
            p0, c0 = stops[i]
            p1, c1 = stops[i + 1]
            if p0 <= t <= p1:
                px[0, y] = lerp(hex_rgb(c0), hex_rgb(c1), (t - p0) / max(1e-6, p1 - p0))
                break
        else:
            px[0, y] = hex_rgb(stops[-1][1])
    return im.resize((W, H))


def radial_alpha(stops, size=512):
    """Alpha mask: stops = [(radius_fraction 0..1, alpha 0..255), ...]."""
    g = Image.radial_gradient("L").resize((size, size), Image.BILINEAR)
    lut = []
    for v in range(256):
        r = v / 255.0
        a = 0
        for i in range(len(stops) - 1):
            r0, a0 = stops[i]
            r1, a1 = stops[i + 1]
            if r0 <= r <= r1:
                a = a0 + (a1 - a0) * (r - r0) / max(1e-6, r1 - r0)
                break
        else:
            a = stops[-1][1] if r >= stops[-1][0] else stops[0][1]
        lut.append(int(max(0, min(255, a))))
    return g.point(lut)


def paste_glow(im, cx, cy, rx, ry, color, stops):
    mask = radial_alpha(stops).resize((max(2, int(rx * 2)), max(2, int(ry * 2))), Image.BILINEAR)
    layer = Image.new("RGB", mask.size, hex_rgb(color))
    im.paste(layer, (int(cx - rx), int(cy - ry)), mask)


def draw_pine(draw, x, base_y, h, w, fill):
    n = max(5, round(h / 26))
    draw.rectangle([x - w * 0.035, base_y - h * 0.16, x + w * 0.035, base_y + h * 0.02], fill=fill)
    for i in range(n):
        k = i / (n - 1)
        ty = base_y - h * 0.08 - k * h * 0.84
        th = h * (0.30 - k * 0.13)
        tw = w * (1 - k * 0.84)
        pts = [(x, ty - th), (x + tw * 0.50, ty), (x + tw * 0.28, ty - th * 0.10), (x + tw * 0.13, ty + th * 0.02),
               (x, ty - th * 0.08), (x - tw * 0.13, ty + th * 0.02), (x - tw * 0.28, ty - th * 0.10), (x - tw * 0.50, ty)]
        draw.polygon(pts, fill=fill)


def render(W=1280, H=720, seed=20261224):
    r = random.Random(seed)
    sr = lambda a, b: a + r.random() * (b - a)
    im = grad_rows(W, H, [(0, "#061d31"), (0.28, "#0d3f5f"), (0.54, "#1a739b"), (0.72, "#0f4665"), (1, "#05182a")])
    # cyan haze high centre + cool glow top right
    paste_glow(im, W * 0.52, H * 0.10, max(W, H) * 0.72, max(W, H) * 0.72, "#a0f4ff",
               [(0, 158), (0.30, 88), (0.62, 30), (1, 0)])
    paste_glow(im, W * 0.86, H * 0.04, W * 0.45, W * 0.45, "#78ebff", [(0, 76), (0.6, 20), (1, 0)])

    def layer(trees, blur=0):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for x, by, h, w, col, al in trees:
            c = hex_rgb(col) + (int(al * 255),)
            draw_pine(d, x, by, h, w, c)
        if blur:
            ov = ov.filter(ImageFilter.GaussianBlur(blur))
        return ov

    # distant
    trees = []
    for _ in range(34):
        h = sr(0.30, 0.56) * H
        trees.append((sr(-0.05, 1.05) * W, H * sr(0.74, 0.86), h, h * sr(0.26, 0.34), "#17506f", 0.55))
    im.paste(layer(trees), (0, 0), layer(trees) if False else layer(trees))
    # mist behind mid layer
    for _ in range(6):
        paste_glow(im, r.random() * W, sr(0.55, 0.9) * H, sr(0.16, 0.42) * W, sr(0.05, 0.13) * H, "#b0ecfc",
                   [(0, r.randint(14, 34)), (0.55, 9), (1, 0)])
    # mid (mostly flanking the glowing centre)
    trees = []
    for _ in range(20):
        x = sr(-0.05, 1.05) * W
        if r.random() < 0.72:
            x = (sr(-0.04, 0.28) if r.random() < 0.5 else sr(0.72, 1.04)) * W
        h = sr(0.44, 0.76) * H
        trees.append((x, H * sr(0.82, 0.94), h, h * sr(0.26, 0.32), "#0c3450", 0.85))
    ov = layer(trees)
    im.paste(ov, (0, 0), ov)
    # light rays
    rays = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    ox, oy = W * 0.52, -H * 0.08
    for i in range(6):
        ang = -0.42 + i * 0.15
        L = H * 1.35
        sp = W * (0.035 + 0.012 * (i % 2))
        ex, ey = ox + math.sin(ang) * L, oy + math.cos(ang) * L
        rd.polygon([(ox, oy), (ex - sp, ey), (ex + sp, ey)], fill=(180, 245, 255, 22))
    rays = rays.filter(ImageFilter.GaussianBlur(8))
    im.paste(rays, (0, 0), rays)
    # near + foreground silhouettes (left/right groups, open centre)
    trees = []
    for _ in range(12):
        x = (sr(-0.06, 0.22) if r.random() < 0.68 else sr(0.78, 1.06)) * W
        h = sr(0.60, 0.92) * H
        trees.append((x, H * sr(0.94, 1.04), h, h * sr(0.26, 0.32), "#082941", 0.96))
    for fx, fy, fh in [(-0.02, 1.10, 1.26), (0.06, 1.12, 0.98), (1.02, 1.12, 1.30), (0.94, 1.13, 1.04)]:
        trees.append((fx * W, fy * H, fh * H, fh * H * 0.29, "#03111f", 1))
    ov = layer(trees)
    im.paste(ov, (0, 0), ov)
    # mist in front
    for _ in range(5):
        paste_glow(im, r.random() * W, sr(0.64, 0.95) * H, sr(0.18, 0.40) * W, sr(0.05, 0.11) * H, "#a8e8fb",
                   [(0, r.randint(12, 26)), (0.55, 8), (1, 0)])
    # glowing snow motes
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    pts = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pts)
    for _ in range(150):
        x, y, rad = r.random() * W, r.random() * H, sr(0.6, 2.3)
        a = r.randint(110, 245)
        z = rad * 2.2 if rad > 1.3 else rad
        gd.ellipse((x - z, y - z, x + z, y + z), fill=(124, 243, 255, int(a * 0.7)))
        pd.ellipse((x - rad, y - rad, x + rad, y + rad), fill=(239, 252, 255, a))
        if rad > 1.55 and r.random() < 0.35:
            s = rad * 3.2
            pd.line((x - s, y, x + s, y), fill=(220, 250, 255, int(a * 0.8)), width=1)
            pd.line((x, y - s, x, y + s), fill=(220, 250, 255, int(a * 0.8)), width=1)
    glow = glow.filter(ImageFilter.GaussianBlur(4))
    im.paste(glow, (0, 0), glow)
    im.paste(pts, (0, 0), pts)
    # soft low fog glow + smooth dark base
    paste_glow(im, W * 0.5, H * 0.82, W * 0.55, W * 0.40, "#8ce2fa", [(0, 42), (0.6, 18), (1, 0)])
    low = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(low)
    for y in range(int(H * 0.58), H):
        t = (y - H * 0.58) / (H * 0.42)
        a = 0 if t < 0.5 else int(224 * ((t - 0.5) / 0.5) ** 1.6)
        col_a = int(77 * (t / 0.5)) if t < 0.5 else int(77 + (224 - 77) * ((t - 0.5) / 0.5) ** 1.6)
        ld.line((0, y, W, y), fill=(3, 14, 25, col_a))
    im.paste(low, (0, 0), low)
    # vignette
    vmask = radial_alpha([(0, 0), (0.55, 0), (1, 170)]).resize((max(W, H), max(W, H)), Image.BILINEAR)
    vx, vy = (max(W, H) - W) // 2, int((max(W, H) - H) * 0.35)
    vmask = vmask.crop((vx, vy, vx + W, vy + H))
    im.paste(Image.new("RGB", (W, H), (2, 10, 20)), (0, 0), vmask)
    return im


def we_exe():
    for p in (Path(r"C:\Program Files (x86)\Steam\steamapps\common\wallpaper_engine\wallpaper32.exe"),
              Path(r"C:\Program Files\Steam\steamapps\common\wallpaper_engine\wallpaper32.exe")):
        if p.is_file():
            return p
    return None


def we_myprojects():
    for p in (Path(r"C:\Program Files (x86)\Steam\steamapps\common\wallpaper_engine\projects\myprojects"),
              Path(r"C:\Program Files\Steam\steamapps\common\wallpaper_engine\projects\myprojects")):
        if p.is_dir():
            return p
    return None


def main():
    WE_PROJECT.mkdir(parents=True, exist_ok=True)
    prev = render(1280, 720)
    prev.save(WE_PROJECT / "preview.jpg", "JPEG", quality=88)
    lock = ASSETS / "lockscreen" / "misty-pines.png"
    render(2560, 1440).save(lock, "PNG", optimize=True)
    print("preview + lockscreen rendered:", lock.exists(), lock.stat().st_size)
    base = we_myprojects()
    if base:
        dst = base / "Abyss_MistyPines"
        dst.mkdir(parents=True, exist_ok=True)
        for f in ("index.html", "project.json", "preview.jpg"):
            shutil.copy2(WE_PROJECT / f, dst / f)
        print("installed to", dst)
        exe = we_exe()
        if exe:
            r = subprocess.run([str(exe), "-control", "openWallpaper", "-file", str(dst / "project.json")], timeout=30, capture_output=True)
            print("openWallpaper rc", r.returncode)
    else:
        print("WE myprojects not found")


if __name__ == "__main__":
    main()
