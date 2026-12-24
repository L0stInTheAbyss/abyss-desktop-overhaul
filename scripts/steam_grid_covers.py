#!/usr/bin/env python3
"""Fill Steam's library grid art from Steam's own CDN (portrait capsule, hero, logo, wide header).

SteamGridDB's API needs a personal API key, so this uses official Steam CDN artwork and places
it in the standard `userdata/<id>/config/grid` folders that Steam (and SteamGridDB Manager) use:
  <appid>p.jpg      portrait capsule (600x900)
  <appid>_hero.jpg  library hero
  <appid>_logo.png  transparent logo
  <appid>.jpg       wide capsule

Usage: python scripts/steam_grid_covers.py [--steam "C:\\Program Files (x86)\\Steam"] [--force]
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CDN = "https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/{name}"
ASSETS = [("p.jpg", "library_600x900.jpg"), ("_hero.jpg", "library_hero.jpg"), ("_logo.png", "logo.png"), (".jpg", "header.jpg")]


def active_user(steam: Path) -> Path | None:
    lu = (steam / "config" / "loginusers.vdf").read_text(encoding="utf-8", errors="ignore")
    best = None
    for sid, body in re.findall(r'"(7656\d+)"\s*\{([^}]*)\}', lu):
        ts = re.search(r'"Timestamp"\s+"(\d+)"', body)
        t = int(ts.group(1)) if ts else 0
        if best is None or t > best[0]:
            best = (t, sid)
    if not best:
        return None
    idx = (int(best[1]) - 76561197960265728)  # SteamID64 -> account id (userdata folder)
    d = steam / "userdata" / str(idx)
    if d.is_dir():
        return d
    dirs = [p for p in (steam / "userdata").iterdir() if p.is_dir() and p.name.isdigit()]
    return dirs[0] if dirs else None


def app_ids(userdata: Path) -> list[int]:
    lc = userdata / "config" / "localconfig.vdf"
    t = lc.read_text(encoding="utf-8", errors="ignore")
    ids = {int(x) for x in re.findall(r'"(\d+)"\s*\{[^{}]*"LastPlayed"', t)}
    steam = userdata.parent.parent
    lf = steam / "config" / "libraryfolders.vdf"
    libs = [steam]
    if lf.exists():
        for p in re.findall(r'"path"\s+"([^"]+)"', lf.read_text(encoding="utf-8", errors="ignore")):
            libs.append(Path(p.replace("\\\\", "\\")))
    for lib in libs:
        for acf in (lib / "steamapps").glob("appmanifest_*.acf") if (lib / "steamapps").exists() else []:
            m = re.search(r'"appid"\s+"(\d+)"', acf.read_text(encoding="utf-8", errors="ignore"))
            if m:
                ids.add(int(m.group(1)))
    return sorted(ids)


def fetch(appid: int, suffix: str, name: str, grid: Path, force: bool) -> tuple[bool, int]:
    dst = grid / f"{appid}{suffix}"
    if dst.exists() and dst.stat().st_size > 0 and not force:
        return True, 0
    req = urllib.request.Request(CDN.format(appid=appid, name=name), headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            data = r.read()
        if len(data) < 500:
            return False, 0
        tmp = dst.with_suffix(dst.suffix + ".part")
        tmp.write_bytes(data)
        tmp.replace(dst)
        return True, len(data)
    except Exception:
        return False, 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steam", default=r"C:\Program Files (x86)\Steam")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    steam = Path(args.steam)
    ud = active_user(steam)
    if not ud:
        print("Kein Steam-Benutzer gefunden.")
        return 2
    ids = app_ids(ud)
    grid = ud / "config" / "grid"
    grid.mkdir(parents=True, exist_ok=True)
    ok = files = 0
    total = 0
    jobs = [(aid, suf, name) for aid in ids for suf, name in ASSETS]
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(fetch, aid, suf, name, grid, args.force) for aid, suf, name in jobs]
        for f in as_completed(futs):
            good, size = f.result()
            if good:
                ok += 1
                total += size
                if size:
                    files += 1
    print(f"Steam-Grid: Benutzer {ud.name}, {len(ids)} Apps, {ok}/{len(jobs)} Artworks vorhanden, {files} neu geladen ({total/1048576:.1f} MB) -> {grid}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
