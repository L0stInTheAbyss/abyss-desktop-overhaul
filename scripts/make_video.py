#!/usr/bin/env python3
"""Build a ready-to-upload YouTube promo video (1920x1080 MP4, no voice-over, synthesized synthwave loop).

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

STEELAR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Microsoft" / "Windows" / "Fonts" / "Steelar.otf"

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from abyss_overhaul import themes  # noqa: E402

SHOTS = ROOT / "docs" / "screenshots"
OUT_DIR = ROOT / "docs" / "promo"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080
FONTS = Path(r"C:\Windows\Fonts")
PINK, CYAN, TXT, MUTED = (255, 91, 208), (53, 224, 255), (240, 236, 255), (173, 166, 232)
BG1, BG2 = (26, 19, 90), (8, 6, 32)
REPO = "github.com/L0stInTheAbyss/abyss-desktop-overhaul"
WEBSITE = "https://github.com/L0stInTheAbyss/abyss-desktop-overhaul"

rnd = random.Random(8)


def font(name, size, index=0):
    p = FONTS / name
    if name == "Steelar.otf":
        p = STEELAR
    try:
        return ImageFont.truetype(str(p), size, index=index)
    except Exception:
        return ImageFont.truetype(str(FONTS / "segoeuib.ttf"), size)


def F(size):
    return font("seguisb.ttf", size)


def FB(size):
    return font("segoeuib.ttf", size)


def FS(size):
    return font("Steelar.otf", size)


def FR(size):
    return font("segoeui.ttf", size)


def c(c, a=255):
    return (c[0], c[1], c[2], a)


def hexc(h, a=255):
    r, g, b = themes.hex_to_rgb(h)
    return (r, g, b, a)


def base():
    """Vaporwave gradient background with glow blobs, stars and petals."""
    im = Image.new("RGB", (W, H), BG2)
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        col = tuple(int(BG1[i] + (BG2[i] - BG1[i]) * t) for i in range(3))
        d.line([(0, y), (W, y)], fill=col)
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
        col = r2.choice([(255, 255, 255), (160, 230, 255), (255, 170, 230)])
        d.ellipse((x, y, x + s, y + s), fill=col)
    for _ in range(14):
        x, y = r2.randint(0, W), r2.randint(0, H)
        rw, rh = r2.randint(8, 16), r2.randint(4, 8)
        petal = Image.new("RGBA", (rw * 2, rh * 2), (0, 0, 0, 0))
        pd = ImageDraw.Draw(petal)
        pd.ellipse((2, 2, rw * 2 - 2, rh * 2 - 2), fill=(255, 140, 205, 70))
        petal = petal.rotate(r2.randint(0, 180), expand=True)
        im.paste(petal, (x, y), petal)
    return im


def brand_footer(im, label="ABYSS'S DESKTOP OVERHAUL"):
    d = ImageDraw.Draw(im)
    d.text((70, H - 62), label, font=FS(22) if STEELAR.exists() else FB(20), fill=PINK)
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
def star(d, cx, cy, r, fill, glow=None):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.36
        pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
    if glow:
        d.polygon([(cx + (x - cx) * 1.25, cy + (y - cy) * 1.25) for x, y in pts], fill=glow)
    d.polygon(pts, fill=fill)


def slide_title():
    im = base()
    d = ImageDraw.Draw(im)
    star(d, W // 2, 265, 64, (255, 246, 191), (255, 91, 208))
    title_text = "ABYSS'S DESKTOP OVERHAUL"
    use_steelar = STEELAR.exists()
    size = 120
    while size > 40:
        fnt = FS(size) if use_steelar else FB(size)
        if d.textlength(title_text, font=fnt) <= 1720:
            break
        size -= 4
    d.text((W // 2, 450), title_text, font=fnt, fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 560), "12 Anime-Themes  ·  Ein Installer  ·  Open Source", font=F(42), fill=CYAN, anchor="mm")
    d.text((W // 2, 650), "Windhawk  ·  YASB Top-Bar  ·  Files  ·  Sortier-Tools  ·  Cursor  ·  Fenster-Ränder", font=FR(28), fill=MUTED, anchor="mm")
    chip_y = 760
    tw = 760
    x0 = (W - tw) // 2
    d.rounded_rectangle((x0, chip_y - 34, x0 + tw, chip_y + 34), radius=34, fill=(255, 91, 208), outline=(255, 200, 240), width=2)
    d.text((W // 2, chip_y), "github.com/L0stInTheAbyss/abyss-desktop-overhaul", font=FB(30), fill=(26, 10, 42), anchor="mm")
    brand_footer(im)
    return im


def slide_themes_intro():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((W // 2, 230), "12 THEMES", font=FS(150) if STEELAR.exists() else FB(130), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 350), "Jedes Theme ändert: Akzent + Palette, Dunkel/Hell, Glas-Tint, Startmenü-Verlauf,", font=FR(30), fill=MUTED, anchor="mm")
    d.text((W // 2, 392), "Fenster-Ränder, Files-Farben, YASB-Bar-Stylesheet und das Cursor-Set.", font=FR(30), fill=MUTED, anchor="mm")
    for i, t in enumerate(themes.THEMES):
        col, row = i % 4, i // 4
        x = 190 + col * 400
        y = 500 + row * 160
        d.rounded_rectangle((x, y, x + 360, y + 126), radius=18, fill=(255, 255, 255, 18) if False else (30, 24, 92), outline=hexc(t["accent"], 220), width=2)
        d.text((x + 20, y + 14), t["id"], font=FS(34) if STEELAR.exists() else FB(28), fill=hexc(t["accent"]))
        d.text((x + 64, y + 12), t["name"], font=FB(24), fill=(255, 255, 255))
        d.text((x + 64, y + 46), t["tag"], font=FR(16), fill=CYAN)
        for j, ccol in enumerate((t["accent"], t["accent2"], "#" + t["glass"][3:])):
            d.ellipse((x + 20 + j * 34, y + 80, x + 44 + j * 34, y + 104), fill=hexc(ccol), outline=(255, 255, 255))
    brand_footer(im)
    return im


def slide_theme(t):
    im = base()
    d = ImageDraw.Draw(im)
    acc = hexc(t["accent"])
    acc2 = hexc(t["accent2"])
    # left text block
    d.text((70, 90), f"THEME {t['id']} / 12", font=F(26), fill=acc2)
    d.text((66, 130), t["id"], font=FS(150) if STEELAR.exists() else FB(120), fill=acc)
    d.text((70, 330), t["name"], font=FB(58), fill=(255, 255, 255))
    d.text((72, 410), t["tag"], font=F(28), fill=acc2)
    y = 470
    for line in wrap(d, t["desc"], FR(27), 560):
        d.text((72, y), line, font=FR(27), fill=(214, 208, 246))
        y += 40
    y += 16
    for j, (lab, ccol) in enumerate((("Akzent", t["accent"]), ("Sekundär", t["accent2"]), ("Glas", "#" + t["glass"][3:]))):
        x = 72 + j * 176
        d.rounded_rectangle((x, y, x + 46, y + 46), radius=12, fill=hexc(ccol), outline=(255, 255, 255), width=2)
        d.text((x + 56, y + 2), lab, font=FR(18), fill=MUTED)
        d.text((x + 56, y + 24), ccol, font=F(18), fill=(255, 255, 255))
    d.text((72, 900), ("Dunkel" if t["mode"] == "dark" else "Hell") + f"  ·  Glas-Blur {t['blur']}  ·  Font {t['display']}", font=FR(22), fill=MUTED)
    # right: screenshot
    paste_shot(im, SHOTS / f"theme-{t['id']}.png", (680, 170, 1170, 658), radius=24, border=True)
    d = ImageDraw.Draw(im)
    d.text((680, 856), "Live-Mockup: Startmenü, Taskbar & Datei-Manager im Theme-Stil", font=FR(22), fill=MUTED)
    brand_footer(im)
    return im


def slide_components():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Was du bekommst", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "7 Komponenten – einzeln an- und abwählbar", font=F(28), fill=CYAN)
    cards = [
        ("accent", "Windows-Akzent + 8-stufige Palette, Dunkel/Hell, Transparenz", PINK),
        ("windhawk", "6 offizielle Mods: Taskbar, Startmenü-Verlauf, Explorer, Fenster-Ränder, Benachrichtigungen, Settings", CYAN),
        ("yasb", "Custom Top-Bar: Uhr, Wetter, Medien, CPU/RAM/Disk, Traffic, Lautstärke, Suche, Power", (155, 140, 255)),
        ("files", "Files Manager: Theme-Farben, Details-Ansicht, Filter, Sortier-Toolbar, Alt+1…0", (255, 179, 92)),
        ("sortier", "Sortier-Tools: Dateityp/Datum, Top-Dateien, Duplikate, leere Ordner, Undo – im Kontextmenü", (124, 243, 255)),
        ("cursors", "15 Neon-Cursor pro Theme (Pfeil, Hand, IBeam, Warten, Resize …)", (255, 125, 225)),
        ("steelar", "Steelar-Schrift für Logo & Uhr der Top-Bar", (242, 210, 139)),
    ]
    for i, (name, desc, col) in enumerate(cards):
        cx = 70 + (i % 3) * 596
        cy = 190 + (i // 3) * 250
        if i == 6:
            cx = 70 + 596
        d.rounded_rectangle((cx, cy, cx + 560, cy + 216), radius=24, fill=(30, 24, 92), outline=c(col, 200), width=2)
        d.text((cx + 28, cy + 22), name.upper(), font=FS(34) if STEELAR.exists() else FB(30), fill=c(col))
        yy = cy + 86
        for line in wrap(d, desc, FR(24), 505):
            d.text((cx + 28, yy), line, font=FR(24), fill=(230, 224, 255))
            yy += 34
    brand_footer(im)
    return im


def slide_windhawk():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Windhawk-Styling", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "6 offizielle Mods · lokal mit Windhawks clang kompiliert · nichts in C:\\Windows gepatcht", font=F(26), fill=CYAN)
    mods = [
        ("Windows 11 Taskbar Styler", "Gläserne Taskbar mit Theme-Tint, Blur & Sättigung"),
        ("Windows 11 Start Menu Styler", "Startmenü mit diagonalem Glas→Akzent2→Akzent-Verlauf & runden Ecken"),
        ("Windows 11 File Explorer Styler", "Explorer-Fenster in Theme-Glas"),
        ("Windows 11 Notification Center Styler", "Benachrichtigungen & Kalender im Theme-Look"),
        ("Windows 11 Settings Styler", "Einstellungen-App transluzent"),
        ("Window Border Customizer", "Dünne, gerundete, themenfarbene Fenster-Ränder – auch maximiert, dezent unfokusiert"),
    ]
    for i, (name, desc) in enumerate(mods):
        y = 200 + i * 128
        d.rounded_rectangle((70, y, W - 70, y + 106), radius=20, fill=(30, 24, 92), outline=(255, 91, 208, 110), width=2)
        d.text((104, y + 16), f"{i + 1:02d}", font=FS(36) if STEELAR.exists() else FB(30), fill=PINK)
        d.text((252, y + 14), name, font=FB(30), fill=(255, 255, 255))
        d.text((252, y + 58), desc, font=FR(24), fill=(208, 202, 244))
    brand_footer(im)
    return im


def slide_files():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Files + Sortier-Tools", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "Sortieren schneller gemacht – direkt im Datei-Manager", font=F(28), fill=CYAN)
    keys = [("Alt+1", "Name"), ("Alt+2", "Datum"), ("Alt+3", "Größe"), ("Alt+4", "Typ"), ("Alt+5", "Richtung"),
            ("Alt+6", "Ordner zuerst"), ("Alt+7", "Dateien zuerst"), ("Alt+8", "Gemischt"), ("Alt+9", "Dual-Pane"), ("Alt+0", "Filter")]
    d.text((70, 190), "Files · Tastenkürzel", font=F(30), fill=PINK)
    for i, (k, v) in enumerate(keys):
        col, row = i % 2, i // 2
        x = 70 + col * 300
        y = 240 + row * 64
        d.rounded_rectangle((x, y, x + 96, y + 46), radius=12, fill=(255, 91, 208), outline=(255, 200, 240), width=2)
        d.text((x + 48, y + 22), k, font=FB(22), fill=(26, 10, 42), anchor="mm")
        d.text((x + 114, y + 8), v, font=FR(26), fill=(232, 226, 255))
    d.text((70, 590), "Toolbar: Sortier-Buttons angeheftet · Details-Ansicht · Ordner zuerst · Filterleiste", font=FR(22), fill=MUTED)
    # right column sortier-tools
    x = 760
    d.text((x, 190), "Sortier-Tools", font=F(30), fill=CYAN)
    items = ["Nach Dateityp sortieren (Bilder, Dokumente, Videos, Audio, Archive, Code …)",
             "Nach Datum sortieren (JJJJ-MM)",
             "Größte Dateien anzeigen (Top 25)",
             "Doppelte Dateien finden (MD5 → _Duplikate)",
             "Leere Ordner entfernen",
             "Undo – letzte Sortierung rückgängig",
             "Vorschau + Bestätigung vor jeder Aktion"]
    y = 250
    for it in items:
        d.ellipse((x, y + 10, x + 14, y + 24), fill=CYAN)
        yy = y
        for line in wrap(d, it, FR(26), 1000):
            d.text((x + 32, yy), line, font=FR(26), fill=(232, 226, 255))
            yy += 36
        y = yy + 20
    d.text((x, 720), "Erreichbar per Desktop-Verknüpfung, Kommandozeile und Rechtsklick-Menü", font=FR(24), fill=MUTED)
    d.text((x, 760), "(auch in Files unter „Weitere Optionen“ → Sortier-Tools)", font=FR(24), fill=MUTED)
    brand_footer(im)
    return im


def slide_safe():
    im = base()
    d = ImageDraw.Draw(im)
    d.text((70, 50), "Sicher & umkehrbar", font=FB(56), fill=(255, 255, 255))
    d.text((70, 124), "Open Source (MIT) · ein Installer · Backup eingebaut", font=F(28), fill=CYAN)
    pts = [
        ("Nur HKCU + Per-User-Apps", "Keine Systemdateien gepatcht, kein Treiber, kein Dienst außer Windhawk selbst."),
        ("Automatisches Backup", "Registry, Files, YASB & Cursor werden vor der ersten Änderung gesichert."),
        ("Ein Klick zum Zurücksetzen", "python installer.py --restore entfernt Styling & stellt alles wieder her."),
        ("Windhawk-Phase mit UAC", "6 Mods aus gepinntem Commit, lokal kompiliert – keine Fremd-Binaries im Repo."),
        ("12 Themes, 7 Komponenten", "Akzent, Windhawk, YASB, Files, Sortier-Tools, Cursor, Steelar – frei kombinierbar."),
        ("GUI + CLI", "Tkinter-Oberfläche oder --theme 08 --components all --yes für Automatisierung."),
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
    d.text((W // 2, 250), "Bereit für dein Desktop-Upgrade?", font=FB(64), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 380), "github.com/L0stInTheAbyss/abyss-desktop-overhaul", font=FB(46), fill=CYAN, anchor="mm")
    d.text((W // 2, 480), "git clone  ·  python installer.py  ·  Theme wählen  ·  fertig", font=F(34), fill=(255, 255, 255), anchor="mm")
    d.text((W // 2, 590), "Release v1.1.1  ·  ZIP-Download  ·  MIT-Lizenz  ·  Open Source", font=FR(28), fill=MUTED, anchor="mm")
    d.text((W // 2, 680), "Wenn's dir gefällt: Star auf GitHub geben  ·  Issues & Ideen willkommen", font=F(30), fill=PINK, anchor="mm")
    brand_footer(im)
    return im


# =========================================================================== music
def synth_music(total_sec: float, path: Path):
    sr = 22050
    n = int(total_sec * sr) + sr
    buf = [0.0] * n
    beat = 60.0 / 100.0
    bar = beat * 4
    roots = [110.00, 87.31, 130.81, 98.00]                     # Am, F, C, G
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
        # bass: 8th pulses
        for k in range(8):
            add(r, t_bar + k * beat / 2, beat / 2 * 0.95, 0.115, saw, decay=2.5)
        # pad chord
        for f in ch:
            add(f, t_bar, bar, 0.028, pad, decay=0.6)
            add(f * 1.004, t_bar, bar, 0.018, pad, decay=0.6)
        # arp: 16th notes up/down chord
        seq = [ch[0] * 2, ch[1] * 2, ch[2] * 2, ch[1] * 2, ch[0] * 4, ch[2] * 2, ch[1] * 4, ch[2] * 4]
        for k in range(16):
            f = seq[k % len(seq)]
            add(f, t_bar + k * beat / 4, beat / 4 * 0.9, 0.042, sq, decay=4.5)
    # fade in/out & normalize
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
def main():
    theme_font_ok = STEELAR.exists()
    print("Steelar available:", theme_font_ok)
    slides = []
    slides.append((slide_title(), 5.0))
    slides.append((slide_themes_intro(), 5.5))
    for t in themes.THEMES:
        slides.append((slide_theme(t), 3.3))
    slides.append((slide_components(), 6.0))
    slides.append((slide_windhawk(), 6.5))
    slides.append((slide_files(), 6.5))
    slides.append((slide_safe(), 6.5))
    slides.append((slide_outro(), 6.0))
    total = sum(d for _, d in slides)
    print("slides:", len(slides), "duration:", round(total, 1), "s")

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
    out = OUT_DIR / "abyss-desktop-overhaul-trailer.mp4"
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(tmp / "slides.txt"),
           "-i", str(music), "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out)]
    print("ffmpeg ...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stderr[-2000:])
        sys.exit(1)
    print("video:", out, round(out.stat().st_size / 1024 / 1024, 2), "MB")
    # cleanup
    for f in tmp.glob("*"):
        try:
            f.unlink()
        except OSError:
            pass
    try:
        tmp.rmdir()
    except OSError:
        pass


if __name__ == "__main__":
    main()
