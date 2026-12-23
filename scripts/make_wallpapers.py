#!/usr/bin/env python3
"""Generate 12 per-theme animated Wallpaper Engine web wallpapers into assets/wallpaper_engine/<key>/."""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from abyss_overhaul import themes, wallpapers  # noqa: E402

OUT = ROOT / "abyss_overhaul" / "assets" / "wallpaper_engine"


def hx(s, a=255):
    if s.startswith("#"):
        r, g, b = themes.hex_to_rgb(s)
        return (r, g, b, a)
    parts = [p.strip() for p in s.replace("rgba(", "").replace(")", "").split(",")]
    a = int(float(parts[3]) * 255) if len(parts) > 3 else 255
    return (int(float(parts[0])), int(float(parts[1])), int(float(parts[2])), a)


def make_preview(theme, path: Path, W=1280, H=720):
    v = wallpapers.palette(theme)
    horizon = int(H * 0.62)
    im = Image.new("RGB", (W, H), hx(v["sky3"])[:3])
    d = ImageDraw.Draw(im)
    stops = [hx(v["sky0"])[:3], hx(v["sky1"])[:3], hx(v["sky2"])[:3], hx(v["sky3"])[:3]]
    for y in range(horizon):
        t = y / horizon
        if t < 0.55:
            u = t / 0.55; c = tuple(int(stops[0][i] + (stops[1][i] - stops[0][i]) * u) for i in range(3))
        elif t < 0.82:
            u = (t - 0.55) / 0.27; c = tuple(int(stops[1][i] + (stops[2][i] - stops[1][i]) * u) for i in range(3))
        else:
            u = (t - 0.82) / 0.18; c = tuple(int(stops[2][i] + (stops[3][i] - stops[2][i]) * u) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    import random
    r = random.Random(8)
    for _ in range(160):
        x, y = r.randint(0, W), r.randint(0, int(horizon * 0.8)); s = r.choice([1, 1, 2])
        d.ellipse((x, y, x + s, y + s), fill=r.choice([(255, 255, 255), hx(v["sky3"])[:3], (170, 225, 255)]))
    cx, cy, R = W // 2, int(horizon - H * 0.16), int(min(W, H) * 0.23)
    sun = Image.new("RGBA", (R * 2, R * 2), (0, 0, 0, 0)); sd = ImageDraw.Draw(sun)
    s1, s2, s3 = hx(v["sun1"])[:3], hx(v["sun2"])[:3], hx(v["sun3"])[:3]
    for y in range(R * 2):
        t = y / (R * 2)
        c = tuple(int(s1[i] + (s2[i] - s1[i]) * (t * 2)) for i in range(3)) if t < 0.5 else tuple(int(s2[i] + (s3[i] - s2[i]) * ((t - 0.5) * 2)) for i in range(3))
        sd.line([(0, y), (R * 2, y)], fill=c + (255,))
    mask = Image.new("L", (R * 2, R * 2), 0); ImageDraw.Draw(mask).ellipse((0, 0, R * 2 - 1, R * 2 - 1), fill=255)
    md = ImageDraw.Draw(mask)
    for i, yy in enumerate(range(int(R * 2 * 0.58), R * 2, 30)):
        md.rectangle((0, yy, R * 2, yy + 5 + i * 2), fill=0)
    sun.putalpha(mask)
    pad = 200
    pim = Image.new("RGBA", (R * 2 + pad * 2, R * 2 + pad * 2), (0, 0, 0, 0)); pim.paste(sun, (pad, pad), sun)
    glow = pim.filter(ImageFilter.GaussianBlur(70))
    im.paste(hx(v["sky3"])[:3], (cx - R - pad, cy - R - pad), glow)
    im.paste((0, 0, 0), (cx - R, cy - R), sun) if False else None
    im_rgba = im.convert("RGBA"); im_rgba.paste(sun, (cx - R, cy - R), sun); im = im_rgba.convert("RGB"); d = ImageDraw.Draw(im)
    # mountains
    for base_y, amp, col, seed in [(horizon + 6, int(H * 0.15), hx(v["mount1"])[:3], 3), (horizon + 18, int(H * 0.10), hx(v["mount2"])[:3], 5)]:
        rr = random.Random(seed); pts = [(0, H)]
        for i in range(23):
            x = W * i / 22; frac = abs(x - W / 2) / (W / 2)
            pts.append((x, base_y - amp * (0.35 + 0.65 * rr.random()) * (0.45 + 0.55 * frac)))
        pts.append((W, H)); d.polygon(pts, fill=col)
    # ground
    g1, g2 = hx(v["ground1"])[:3], hx(v["ground2"])[:3]
    for y in range(horizon, H):
        t = (y - horizon) / (H - horizon); d.line([(0, y), (W, y)], fill=tuple(int(g1[i] + (g2[i] - g1[i]) * t) for i in range(3)))
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(grid)
    a2, ac = hx(v["a2_rgb"])[:3], hx(v["a_rgb"])[:3]
    for i in range(-26, 27):
        gd.line([(W // 2, horizon + 3), (W // 2 + i * 65, H)], fill=a2 + (150,), width=2)
    y = horizon + 3; step = 4.0
    while y < H:
        gd.line([(0, y), (W, y)], fill=ac + (170,), width=2); step *= 1.30; y += step
    grid = Image.alpha_composite(grid.filter(ImageFilter.GaussianBlur(3)), grid)
    im.paste(grid, (0, 0), grid)
    d = ImageDraw.Draw(im)
    d.line([(0, horizon), (W, horizon)], fill=hx(v["sky3"])[:3], width=2)
    im.save(path, "JPEG", quality=86)


def main():
    for t in themes.THEMES:
        d = OUT / t["key"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(wallpapers.html_for(t), encoding="utf-8")
        (d / "project.json").write_text(wallpapers.project_json(t), encoding="utf-8")
        make_preview(t, d / "preview.jpg")
        print("wallpaper:", t["key"])
    base = wallpapers.we_myprojects()
    if base:
        wallpapers.install_all(print)
    else:
        print("WE myprojects not found - assets generated only")


if __name__ == "__main__":
    main()
