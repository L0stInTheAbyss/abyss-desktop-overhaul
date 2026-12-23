#!/usr/bin/env python3
"""Build a ready-to-upload YouTube promo video (1920x1080 MP4, English text, synthesized synthwave loop).

Requirements: Pillow, imageio-ffmpeg (pip install -r requirements-dev.txt imageio-ffmpeg), Windows fonts.
Output: docs/promo/abyss-desktop-overhaul-trailer.mp4
"""
from __future__ import annotations

import math
import os
import random
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from abyss_overhaul import themes  # noqa: E402

SHOTS = ROOT / "docs" / "screenshots"
OUT_DIR = ROOT / "docs" / "promo"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FONTS = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
STEELAR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Microsoft" / "Windows" / "Fonts" / "Steelar.otf"
PINK, CYAN, TXT, MUTED = (255, 91, 208), (53, 224, 255), (240, 236, 255), (173, 166, 232)
BG1, BG2 = (26, 19, 90), (8, 6, 32)
REPO = "github.com/L0stInTheAbyss/abyss-desktop-overhaul"

EN = {
    "sakura_glass": ("Light · sky blue + sakura pink · milky glass",
                     "Soft sky blue and white, frosted glass panels, pink sakura petals and very round corners. The friendliest, softest anime look."),
    "celestial_navy": ("Dark · midnight navy + cyan stars",
                       "Deep midnight navy with glowing cyan glass edges and star particles. The classic dark anime night look."),
    "manga_pop": ("Light · white + royal blue comic panels",
                  "White panels with bold royal-blue outlines, halftone dots and hard shadows like a manga panel. Playful and tidy."),
    "lofi_blue_hour": ("Dark · indigo + warm amber lamp",
                       "Muted indigo and slate blue, warm amber lamp accents and cosy cards. Like a lo-fi stream in the evening."),
    "kawaii_pastel": ("Light · baby blue + lavender, pills & sparkles",
                      "Baby blue, lavender and white with pill buttons, glossy round tiles and tiny sparkle stars. Very soft and round."),
    "neon_tokyo_techwear": ("Dark · slate + electric azure HUD",
                            "Dark slate blue with electric azure HUD lines, corner markers and circuit motifs. Futuristic anime design with sharp edges."),
    "ghibli_sky": ("Light · watercolour clouds & sky",
                   "Sky blue and white, soft watercolour clouds and gentle glass translucency. Feels like a hand-painted anime film on a summer morning."),
    "vaporwave_sapphire": ("Dark · sapphire + pink/cyan neon",
                           "Sapphire blue with violet and pink neon glow, glossy reflections and a hint of retro grid. Stylish 80s anime neon night."),
    "frosted_crystal": ("Light · ice white + glacier blue acrylic",
                        "Ice white and glacier blue with heavy frosted acrylic, ice crystal highlights and fine snowflakes. Cool, clear and minimal."),
    "sumie_midnight": ("Dark · ink navy, gold lines, minimal",
                       "Deep ink navy with washi paper texture, indigo brush strokes and thin gold lines. Calm Japanese minimalism."),
    "starlight_idol": ("Dark · royal blue + champagne gold stage",
                       "Royal blue and white with champagne gold, sparkles, starlight and a stage-light glow. The most glamorous magical-girl look."),
    "aqua_current": ("Dark · teal/azure waves, fresh & sporty",
                     "Ocean teal to azure with wave-shaped glass edges, glossy droplets and fresh accents. Sporty summer anime vibe."),
}


def font(name, size):
    p = STEELAR if name == "Steelar.otf" else FONTS / name
    try:
        return ImageFont.truetype(str(p), size)
    except Exception:
        return ImageFont.truetype(str(FONTS / "segoeuib.ttf"), size)


def F(size): return font("seguisb.ttf", size)
def FB(size): return font("segoeuib.ttf", size)
def FS(size): return font("Steelar.otf", size) if STEELAR.is_file() else FB(int(size * 0.9))
def FR(size): return font("segoeui.ttf", size)


def c(col, a=255): return (col[0], col[1], col[2], a)


def hexc(h, a=255):
    r, g, b = themes.hex_to_rgb(h)
    return (r, g, b, a)


def star(d, cx, cy, r, fill, glow=None):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.36
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    if glow:
        d.polygon([(cx + (x - cx) * 1.25, cy + (y - cy) * 1.25) for x, y in pts], fill=glow)
    d.polygon(pts, fill=fill)


def base():
    """Vaporwave gradient background with glow blobs, stars and petals."""
    im = Image.new("RGB", (W, H), BG2)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3)))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse((-250, -320, 750, 520), fill=(255, 91, 208, 55))
    od.ellipse((W - 650, H - 500, W + 250, H + 300), fill=(53, 224, 255, 45))
    od.ellipse((W - 600, -300, W + 200, 300), fill=(124, 86, 255, 55))
    ov = ov.filter(ImageFilter.GaussianBlur(160))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)
    r2 = random.Random(11)
    for _ in range(70):
        x, y = r2.randint(0, W), r2.randint(0, H)
        s = r2.choice([1, 1, 2, 2, 3])
        d.ellipse((x, y, x + s, y + s), fill=r2.choice([(255, 255, 255), (160, 230, 255), (255, 170, 230)]))
    for _ in range(14):
        x, y = r2.randint(0, W), r2.randint(0, H)
        rw, rh = r2.randint(8, 16), r2.randint(4, 8)
        petal = Image.new("RGBA", (rw * 2, rh * 2), (0, 0, 0, 0))
        ImageDraw.Draw(petal).ellipse((2, 2, rw * 2 - 2, rh * 2 - 2), fill=(255, 140, 205, 70))
        petal = petal.rotate(r2.randint(0, 180), expand=True)
        im.paste(petal, (x, y), petal)
    return im


def brand_footer(im, label="ABYSS'S DESKTOP OVERHAUL"):
    d = ImageDraw.Draw(im)
    d.text((70, H - 62), label, font=FS(22), fill=PINK)
    tw = d.textlength(REPO, font=FR(20))
    d.text((W - 70 - tw, H - 58), REPO, font=FR(20), fill=MUTED)
    for x in range(70, W - 70):
        t = (x - 70) / (W - 140)
        col = tuple(int(PINK[i] + (CYAN[i] - PINK[i]) * t) for i in range(3))
        d.point((x, H - 20), fill=col)
        d.point((x, H - 19), fill=col)


def wrap(draw, text, fnt, max_width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if draw.textlength(test, font=fnt) <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_shot(im, path, box, radius=22, border=None):
    x, y, w, h = box
    shot = Image.open(path).convert("RGB").resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    shadow = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((40, 40, w + 40, h + 40), radius=radius, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    im.paste(shadow, (x - 40, y - 32), shadow)
    im.paste(shot, (x, y), mask)
    if border:
        d = ImageDraw.Draw(im)
        for i in range(4):
            col = tuple(int(PINK[k] + (CYAN[k] - PINK[k]) * ((i + 1) / 5)) for k in range(3))
            d.rounded_rectangle((x - i, y - i, x + w + i, y + h + i), radius=radius + i, outline=col, width=2)


# =========================================================================== slides
def slide_title():
    im = base()
    d = ImageDraw.Draw(im)
    star(d, W // 2, 265, 64, (255, 246, 191), (255, 91, 208))
    title_text = "ABYSS'S DESKTOP OVERHAUL"
    size = 120
    while size > 40:
        fnt = FS(size)
        if d.textlength(title_text, font=fnt) <= 1720:
            break
        size -= 4
    d.text((W // 2, 450), title_text, font=fnt, fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 560), "12 Anime Themes  ·  One Installer  ·  Open Source", font=F(42), fill=CYAN, anchor="mm")
    d.text((W // 2, 650), "Windhawk  ·  YASB Top Bar  ·  Files  ·  Sortier-Tools  ·  Cursors  ·  Window Borders", font=FR(27), fill=MUTED, anchor="mm")
    tw = 780
    x0 = (W - tw) // 2
    d.rounded_rectangle((x0, 726, x0 + tw, 794), radius=34, fill=(255, 91, 208), outline=(255, 200, 240), width=2)
    d.text((W // 2, 760), REPO, font=FB(30), fill=(26, 10, 42), anchor="mm")
    brand_footer(im)
    return im


def slide_themes_intro():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((W // 2, 210), "12 THEMES", font=FS(150), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 330), "Every theme changes: accent + palette, dark/light mode, glass tint, Start menu gradient,", font=FR(29), fill=MUTED, anchor="mm")
    d.text((W // 2, 370), "window borders, Files colors, YASB bar stylesheet and its own neon cursor set.", font=FR(29), fill=MUTED, anchor="mm")
    for i, t in enumerate(themes.THEMES):
        col, row = i % 4, i // 4
        x = 190 + col * 400
        y = 490 + row * 160
        d.rounded_rectangle((x, y, x + 360, y + 126), radius=18, fill=(30, 24, 92), outline=hexc(t["accent"], 220), width=2)
        d.text((x + 18, y + 14), t["id"], font=FS(34), fill=hexc(t["accent"]))
        d.text((x + 108, y + 12), t["name"], font=FB(22), fill=(255, 255, 255))
        tag_line = " · ".join(EN[t["key"]][0].split(" · ")[:2])
        tf = FR(14)
        while d.textlength(tag_line, font=tf) > 236 and len(tag_line) > 4:
            tag_line = tag_line[:-2] + "…" if not tag_line.endswith("…") else tag_line[:-2] + "…"
        d.text((x + 108, y + 46), tag_line, font=tf, fill=CYAN)
        for j, ccol in enumerate((t["accent"], t["accent2"], "#" + t["glass"][3:])):
            d.ellipse((x + 20 + j * 34, y + 80, x + 44 + j * 34, y + 104), fill=hexc(ccol), outline=(255, 255, 255))
    brand_footer(im)
    return im


def slide_theme(t):
    im = base()
    d = ImageDraw.Draw(im)
    acc, acc2 = hexc(t["accent"]), hexc(t["accent2"])
    tag, desc = EN[t["key"]]
    d.text((70, 90), f"THEME {t['id']} / 12", font=F(26), fill=acc2)
    d.text((66, 130), t["id"], font=FS(150), fill=acc)
    d.text((70, 330), t["name"], font=FB(58), fill=(255, 255, 255))
    d.text((72, 410), tag, font=F(28), fill=acc2)
    y = 470
    for line in wrap(d, desc, FR(27), 560):
        d.text((72, y), line, font=FR(27), fill=(214, 208, 246))
        y += 40
    y += 16
    for j, (lab, ccol, hx) in enumerate((("Accent", t["accent"], t["accent"]), ("Secondary", t["accent2"], t["accent2"]), ("Glass", "#" + t["glass"][3:], "#" + t["glass"][3:]))):
        x = 72 + j * 190
        d.rounded_rectangle((x, y, x + 46, y + 46), radius=12, fill=hexc(ccol), outline=(255, 255, 255), width=2)
        d.text((x + 56, y + 2), lab, font=FR(18), fill=MUTED)
        d.text((x + 56, y + 24), hx, font=F(18), fill=(255, 255, 255))
    d.text((72, 900), ("Dark" if t["mode"] == "dark" else "Light") + f"  ·  Glass blur {t['blur']}  ·  Font {t['display']}", font=FR(22), fill=MUTED)
    paste_shot(im, SHOTS / f"theme-{t['id']}.png", (680, 170, 1170, 658), radius=24, border=True)
    d = ImageDraw.Draw(im)
    d.text((680, 856), "Live mockup: Start menu, taskbar & file manager in the theme style", font=FR(22), fill=MUTED)
    brand_footer(im)
    return im


def slide_components():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "What you get", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "7 components – toggle each one on or off", font=F(28), fill=CYAN)
    cards = [
        ("accent", "Windows accent + 8-shade palette, dark/light mode, transparency", PINK),
        ("windhawk", "10 official mods: taskbar, Start menu gradient, Explorer, window borders, Task Manager, Brave tabs, notifications, Settings", CYAN),
        ("yasb", "Custom top bar: clock, weather, media, CPU/RAM/disk, traffic, volume, search, power", (155, 140, 255)),
        ("files", "Files manager: theme colors, details view, filter bar, sort toolbar, Alt+1…0", (255, 179, 92)),
        ("sortier", "Sortier-Tools: type/date sorting, top files, duplicates, empty folders, undo – in the context menu", (124, 243, 255)),
        ("cursors", "15 neon cursors per theme (arrow, hand, I-beam, wait, resize …)", (255, 125, 225)),
        ("steelar", "Steelar display font for the top bar logo & clock", (242, 210, 139)),
    ]
    for i, (name, desc, col) in enumerate(cards):
        cx = 70 + (i % 3) * 596
        cy = 190 + (i // 3) * 250
        if i == 6:
            cx = 70 + 596
        d.rounded_rectangle((cx, cy, cx + 560, cy + 216), radius=24, fill=(30, 24, 92), outline=c(col, 200), width=2)
        d.text((cx + 28, cy + 22), name.upper(), font=FS(34), fill=c(col))
        yy = cy + 86
        for line in wrap(d, desc, FR(24), 505):
            d.text((cx + 28, yy), line, font=FR(24), fill=(230, 224, 255))
            yy += 34
    brand_footer(im)
    return im


def slide_windhawk():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 40), "Windhawk styling", font=FB(52), fill=(255, 255, 255))
    d.text((70, 106), "10 official mods · compiled locally with Windhawk's clang · nothing in C:\\Windows patched", font=F(25), fill=CYAN)
    mods = [
        ("Windows 11 Taskbar Styler", "Glassy taskbar with theme tint, blur & saturation"),
        ("Windows 11 Start Menu Styler", "Start menu with a diagonal glass → accent2 → accent gradient & rounded corners"),
        ("Windows 11 File Explorer Styler", "Explorer windows in theme glass"),
        ("Window Border Customizer", "Thin rounded theme-colored window borders – normal, maximized, unfocused, menus & tooltips"),
        ("Translucent Task Manager", "Acrylic Task Manager on all pages + XAML row font"),
        ("Task Manager Tab Slide Animation", "Smooth slide transition between Processes, Performance, …"),
        ("Brave Acrylic", "Glassy tab strip, toolbar & address bar in Brave + blurred native menus"),
        ("Translucent Windows", "Supplies the blur behind Brave – scoped to brave.exe only"),
        ("Windows 11 Notification Center Styler", "Notifications & calendar in the theme look"),
        ("Windows 11 Settings Styler", "Settings app with translucency"),
    ]
    for i, (name, desc) in enumerate(mods):
        y = 164 + i * 84
        d.rounded_rectangle((70, y, W - 70, y + 74), radius=16, fill=(30, 24, 92), outline=(255, 91, 208, 110), width=2)
        d.text((100, y + 16), f"{i + 1:02d}", font=FS(30), fill=PINK)
        d.text((196, y + 8), name, font=FB(26), fill=(255, 255, 255))
        d.text((196, y + 40), desc, font=FR(21), fill=(208, 202, 244))
    brand_footer(im)
    return im


def slide_files():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Files + Sortier-Tools", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "Sorting made faster – right inside your file manager", font=F(28), fill=CYAN)
    keys = [("Alt+1", "Name"), ("Alt+2", "Date"), ("Alt+3", "Size"), ("Alt+4", "Type"), ("Alt+5", "Direction"),
            ("Alt+6", "Folders first"), ("Alt+7", "Files first"), ("Alt+8", "Mixed"), ("Alt+9", "Dual pane"), ("Alt+0", "Filter")]
    d.text((70, 190), "Files · keyboard shortcuts", font=F(30), fill=PINK)
    for i, (k, v) in enumerate(keys):
        col, row = i % 2, i // 2
        x = 70 + col * 320
        y = 240 + row * 64
        d.rounded_rectangle((x, y, x + 100, y + 46), radius=12, fill=(255, 91, 208), outline=(255, 200, 240), width=2)
        d.text((x + 50, y + 22), k, font=FB(22), fill=(26, 10, 42), anchor="mm")
        d.text((x + 118, y + 8), v, font=FR(26), fill=(232, 226, 255))
    d.text((70, 590), "Toolbar: pinned sort buttons · details view · folders first · filter bar", font=FR(22), fill=MUTED)
    x = 780
    d.text((x, 190), "Sortier-Tools", font=F(30), fill=CYAN)
    items = ["Sort by file type (images, documents, videos, audio, archives, code …)",
             "Sort by date (YYYY-MM folders)",
             "Show biggest files (top 25)",
             "Find duplicate files (MD5 → _Duplicates)",
             "Remove empty folders",
             "Undo – revert the last sorting operation",
             "Preview + confirmation before every action"]
    y = 250
    for it in items:
        d.ellipse((x, y + 10, x + 14, y + 24), fill=CYAN)
        yy = y
        for line in wrap(d, it, FR(26), 1000):
            d.text((x + 32, yy), line, font=FR(26), fill=(232, 226, 255))
            yy += 36
        y = yy + 20
    d.text((x, 720), "Available via desktop shortcut, command line and right-click menu", font=FR(24), fill=MUTED)
    d.text((x, 760), "(also in Files under \"Show more options\" → Sortier-Tools)", font=FR(24), fill=MUTED)
    brand_footer(im)
    return im


def slide_safe():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Safe & reversible", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "Open source (MIT) · one installer · built-in backup", font=F(28), fill=CYAN)
    pts = [
        ("HKCU + per-user apps only", "No system files patched, no driver, no service besides Windhawk itself."),
        ("Automatic backup", "Registry, Files, YASB and cursors are saved before the first change."),
        ("One-command rollback", "python installer.py --restore removes the styling and restores everything."),
        ("UAC only for Windhawk", "10 mods from a pinned commit, compiled locally – no third-party binaries in the repo."),
        ("12 themes, 7 components", "Accent, Windhawk, YASB, Files, Sortier-Tools, cursors, Steelar – mix as you like."),
        ("GUI + CLI", "Tkinter interface or --theme 08 --components all --yes for automation."),
    ]
    for i, (title, desc) in enumerate(pts):
        col, row = i % 2, i // 2
        x = 70 + col * 900
        y = 210 + row * 230
        d.rounded_rectangle((x, y, x + 850, y + 190), radius=24, fill=(30, 24, 92), outline=(53, 224, 255, 110), width=2)
        d.text((x + 30, y + 22), title, font=FB(32), fill=PINK if col == 0 else CYAN)
        yy = y + 84
        for line in wrap(d, desc, FR(26), 780):
            d.text((x + 30, yy), line, font=FR(26), fill=(226, 220, 252))
            yy += 36
    brand_footer(im)
    return im


def slide_outro():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((W // 2, 250), "Ready for your desktop upgrade?", font=FB(64), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 380), REPO, font=FB(46), fill=CYAN, anchor="mm")
    d.text((W // 2, 480), "git clone  ·  python installer.py  ·  pick a theme  ·  done", font=F(34), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 590), "Release v1.1.3  ·  ZIP download  ·  MIT license  ·  Open source", font=FR(28), fill=MUTED, anchor="mm")
    d.text((W // 2, 680), "If you like it: star on GitHub  ·  issues & ideas welcome", font=F(30), fill=PINK, anchor="mm")
    brand_footer(im)
    return im


# =========================================================================== music
def synth_music(total_sec: float, path: Path):
    sr = 22050
    n = int(total_sec * sr) + sr
    buf = [0.0] * n
    beat = 60.0 / 100.0
    bar = beat * 4
    roots = [110.00, 87.31, 130.81, 98.00]
    chords = [[220.00, 261.63, 329.63], [174.61, 220.00, 261.63], [261.63, 329.63, 392.00], [196.00, 246.94, 293.66]]

    def add(freq, t0, dur, amp, harmonics, decay=3.0):
        i0 = int(t0 * sr)
        m = int(dur * sr)
        if i0 >= n:
            return
        m = min(m, n - i0)
        w = 2 * math.pi * freq / sr
        for k in range(m):
            t = k / sr
            env = min(1.0, t * 200.0) * math.exp(-decay * t / dur)
            s = 0.0
            for h, a in harmonics:
                s += a * math.sin(w * h * k)
            buf[i0 + k] += s * env * amp

    saw = [(1, 1.0), (2, 0.5), (3, 0.33), (4, 0.22), (5, 0.12)]
    sq = [(1, 1.0), (3, 0.3), (5, 0.12)]
    pad = [(1, 1.0), (2, 0.25)]
    bars = int(total_sec / bar) + 1
    for b in range(bars):
        t_bar = b * bar
        r = roots[b % 4]
        ch = chords[b % 4]
        for k in range(8):
            add(r, t_bar + k * beat / 2, beat / 2 * 0.95, 0.115, saw, decay=2.5)
        for f in ch:
            add(f, t_bar, bar, 0.028, pad, decay=0.6)
            add(f * 1.004, t_bar, bar, 0.018, pad, decay=0.6)
        seq = [ch[0] * 2, ch[1] * 2, ch[2] * 2, ch[1] * 2, ch[0] * 4, ch[2] * 2, ch[1] * 4, ch[2] * 4]
        for k in range(16):
            add(seq[k % len(seq)], t_bar + k * beat / 4, beat / 4 * 0.9, 0.042, sq, decay=4.5)
    fin = int(1.5 * sr)
    fout = int(3.0 * sr)
    total = int(total_sec * sr)
    peak = max(1e-9, max(abs(x) for x in buf[:total]))
    gain = 0.82 / peak
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(total):
            v = buf[i] * gain
            if i < fin:
                v *= i / fin
            if i > total - fout:
                v *= (total - i) / fout
            frames += struct.pack("<h", int(max(-1, min(1, v)) * 32000))
        wf.writeframes(frames)


# =========================================================================== main
def build(out_dir: Path = OUT_DIR, name: str = "abyss-desktop-overhaul-trailer.mp4", log=print):
    slides = [(slide_title(), 5.0), (slide_themes_intro(), 5.5)]
    for t in themes.THEMES:
        slides.append((slide_theme(t), 3.3))
    slides += [(slide_components(), 6.0), (slide_windhawk(), 6.5), (slide_files(), 6.5), (slide_safe(), 6.5), (slide_outro(), 6.0)]
    total = sum(d for _, d in slides)
    log(f"slides: {len(slides)} duration: {total:.1f}s")
    util_dir = out_dir
    util_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="ado_video_"))
    concat = []
    for i, (im, dur) in enumerate(slides):
        p = tmp / f"slide_{i:03d}.png"
        im.save(p, "PNG")
        concat.append(f"file '{p.as_posix()}'\nduration {dur}\n")
    concat.append(f"file '{(tmp / f'slide_{len(slides) - 1:03d}.png').as_posix()}'\n")
    (tmp / "slides.txt").write_text("".join(concat), encoding="utf-8")
    music = tmp / "music.wav"
    synth_music(total, music)
    import imageio_ffmpeg
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out = out_dir / name
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "slides.txt"),
           "-i", str(music), "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    log("ffmpeg ...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        log(r.stderr[-2000:])
        raise SystemExit(1)
    log(f"video: {out} {out.stat().st_size / 1024 / 1024:.2f} MB")
    # thumbnail from the title card (frame at 2.5 s)
    thumb = out_dir / "thumbnail.png"
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-ss", "2.5", "-i", str(out),
                    "-frames:v", "1", "-vf", "scale=1280:-1", str(thumb)], capture_output=True, text=True)
    for f in tmp.glob("*"):
        try:
            f.unlink()
        except OSError:
            pass
    try:
        tmp.rmdir()
    except OSError:
        pass
    return out, total


def main():
    build()


if __name__ == "__main__":
    main()
