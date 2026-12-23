#!/usr/bin/env python3
"""Render the 12 gallery mockups to static PNG previews (docs/screenshots/theme-XX.png) using headless Brave/Chromium."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "docs" / "gallery.html"
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

CANDIDATES = [
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def find_browser():
    for c in CANDIDATES:
        if Path(c).is_file():
            return c
    return None


def main():
    browser = find_browser()
    if not browser:
        sys.exit("Kein Chromium-Browser (Brave/Edge/Chrome) gefunden.")
    html = GALLERY.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    # show only the mockup screen (crop the meta) and fit card to width 1180
    themes = []
    for m in re.finditer(r'<article class="card theme-(\d+)" id="s\1"[^>]*>.*?</article>', html, re.S):
        themes.append((m.group(1), m.group(0)))
    print("cards:", len(themes))
    tmp = Path(tempfile.mkdtemp(prefix="ado_preview_"))
    for tid, article in themes:
        # keep only the screen part for a clean 16:9 preview
        screen = re.search(r'<div class="screen">.*?</div>\s*</div>\s*</div>\s*</div>\s*</div>', article, re.S)
        card_open = re.search(r'<article class="card theme-\d+" id="s\d+" style="([^"]*)"', article).group(1)
        # simpler: take the article, drop the .meta block
        art = re.sub(r'<div class="meta">.*?</div>\s*</article>', '</article>', article, flags=re.S)
        page = f'''<!doctype html><html lang="de"><head><meta charset="utf-8"><style>{style}
html,body{{background:#05070f;overflow:hidden}}
main{{display:block;padding:0;margin:0;max-width:none}}
.card{{border-radius:0;border:none;box-shadow:none}}
.screen{{border-bottom:none}}
</style></head><body>{art}</body></html>'''
        hp = tmp / f"theme_{tid}.html"
        hp.write_text(page, encoding="utf-8")
        out = OUT / f"theme-{tid}.png"
        if out.exists():
            out.unlink()
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--window-size=1280,720", f"--screenshot={out}", hp.as_uri()], capture_output=True, timeout=90)
        ok = out.exists() and out.stat().st_size > 10000
        print(tid, "OK" if ok else "FAIL", out.stat().st_size if out.exists() else 0)
        time.sleep(0.3)
    # clean temp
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
