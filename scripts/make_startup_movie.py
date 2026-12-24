#!/usr/bin/env python3
"""Render the 'Misty Pines' Steam startup movie (VP9/WebM, 1280x720, 6.8 s) with PIL + ffmpeg."""
from __future__ import annotations

import math
import os
import random
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import make_misty_pines as mp  # noqa: E402
import make_wallpapers  # noqa: E402

W, H, FPS, DUR = 1280, 720, 30, 6.8
OUT = ROOT / "abyss_overhaul" / "assets" / "steam" / "misty_pines_startup.webm"


def find_ffmpeg() -> str:
    local = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "WinGet" / "Packages"
    for p in local.glob("Gyan.FFmpeg_*/*/bin/ffmpeg.exe"):
        return str(p)
    return "ffmpeg"


def font(paths, size):
    for p in paths:
        if p and Path(p).is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def hexa(h, a=255):
    return mp.hex_rgb(h) + (a,)


def main():
    random.seed(7)
    base = mp.render(W, H, seed=20261224).convert("RGBA")

    # drifting mist sprites
    mist_mask = mp.radial_alpha([(0, 26), (0.55, 12), (1, 0)], 256)
    mist_colors = ["#b8ecff", "#8fdcff", "#d6f4ff"]
    mists = []
    for i in range(4):
        sw, sh = 760, 240
        mask = mist_mask.resize((sw, sh), Image.BILINEAR)
        spr = Image.new("RGB", (sw, sh), mp.hex_rgb(mist_colors[i % 3]))
        rgba = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
        rgba.paste(spr, (0, 0), mask)
        mists.append({"img": rgba, "y": int(H * (0.55 + 0.09 * i)), "speed": 28 + 9 * i, "x0": i * 420})

    # particles
    parts = [dict(x=random.random() * W, y=random.random() * H, r=random.uniform(0.7, 2.4), vy=random.uniform(6, 22),
                  ph=random.random() * 6.28, tw=random.uniform(0.7, 2.4)) for _ in range(90)]

    # title layer
    title = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(title)
    local_fonts = Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts" / "Steelar.otf"
    fpaths = [local_fonts, ROOT / "abyss_overhaul" / "assets" / "fonts" / "Steelar.otf"]
    f_big = font(fpaths, 100)
    f_small = font([r"C:\Windows\Fonts\seguisb.ttf", r"C:\Windows\Fonts\segoeui.ttf"], 22)
    text = "MISTY PINES"
    bb = td.textbbox((0, 0), text, font=f_big)
    tw = bb[2] - bb[0]
    if tw > W * 0.78:
        f_big = font(fpaths, int(100 * W * 0.78 / tw))
        bb = td.textbbox((0, 0), text, font=f_big)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx, ty = (W - tw) // 2 - bb[0], int(H * 0.40) - th // 2 - bb[1]
    td.text((tx, ty), text, font=f_big, fill=(245, 252, 255, 255))
    sub = "A B Y S S ' S   D E S K T O P   O V E R H A U L"
    sb = td.textbbox((0, 0), sub, font=f_small)
    td.text(((W - (sb[2] - sb[0])) // 2 - sb[0], ty + th + 58 - sb[1]), sub, font=f_small, fill=(165, 236, 255, 255))
    glow = title.filter(ImageFilter.GaussianBlur(14))
    title = Image.alpha_composite(glow, title)

    ff = find_ffmpeg()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ff, "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "34", "-pix_fmt", "yuv420p", "-row-mt", "1",
           "-deadline", "good", "-cpu-used", "2", str(OUT)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        frame = base.copy()
        # mist drift
        for m in mists:
            span = W + m["img"].width
            x = int((m["x0"] + t * m["speed"]) % span) - m["img"].width
            y = m["y"] + int(math.sin(t * 0.6 + m["x0"]) * 10)
            frame.paste(m["img"], (x, y), m["img"]) if False else frame.alpha_composite(m["img"], (max(0, x), y)) if x >= 0 and x + m["img"].width <= W else frame.paste(m["img"], (x, y), m["img"])
        # particles
        gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        gd, pd = ImageDraw.Draw(gl), ImageDraw.Draw(pt)
        for p in parts:
            y = (p["y"] + t * p["vy"]) % (H + 8) - 4
            x = (p["x"] + math.sin(t * 0.8 + p["ph"]) * 10) % W
            a = int(255 * (0.35 + 0.65 * abs(math.sin(t * p["tw"] + p["ph"]))))
            pd.ellipse((x - p["r"], y - p["r"], x + p["r"], y + p["r"]), fill=(239, 252, 255, a))
            if p["r"] > 1.6:
                s = p["r"] * 3.0
                pd.line((x - s, y, x + s, y), fill=(220, 250, 255, int(a * 0.8)), width=1)
                pd.line((x, y - s, x, y + s), fill=(220, 250, 255, int(a * 0.8)), width=1)
            gd.ellipse((x - p["r"] * 2, y - p["r"] * 2, x + p["r"] * 2, y + p["r"] * 2), fill=(124, 243, 255, int(a * 0.5)))
        gl = gl.filter(ImageFilter.GaussianBlur(4))
        frame.alpha_composite(gl); frame.alpha_composite(pt)
        # title fade in/out
        ta = 0.0
        if 0.6 <= t <= 2.0:
            ta = (t - 0.6) / 1.4
        elif 2.0 < t <= 5.2:
            ta = 1.0
        elif 5.2 < t <= 6.2:
            ta = max(0.0, 1.0 - (t - 5.2) / 1.0)
        ta = max(0.0, min(1.0, ta))
        if ta > 0:
            layer = title.copy()
            if ta < 1.0:
                layer.putalpha(layer.getchannel("A").point(lambda v: int(v * ta)))
            frame.alpha_composite(layer)
        # global fade from/to black
        fade = min(1.0, t / 0.6, (DUR - t) / 0.9)
        if fade < 1.0:
            black = Image.new("RGBA", (W, H), (2, 11, 20, int(255 * (1.0 - max(0.0, fade)))))
            frame.alpha_composite(black)
        proc.stdin.write(frame.convert("RGB").tobytes())
    proc.stdin.close()
    proc.wait()
    print("movie:", OUT, OUT.stat().st_size if OUT.exists() else "MISSING", "rc", proc.returncode)


if __name__ == "__main__":
    main()
