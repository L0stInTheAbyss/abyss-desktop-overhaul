"""Per-theme animated Wallpaper Engine web wallpapers (12 variants) + installation helpers."""
from __future__ import annotations

import json
import shutil
import string
import subprocess
from pathlib import Path

from . import themes, util

HTML = string.Template(r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>$title</title>
<style>html,body{margin:0;height:100%;overflow:hidden;background:$sky0}canvas{display:block;width:100vw;height:100vh}</style>
</head><body><canvas id="c"></canvas><script>
(() => {
  const cv = document.getElementById('c'), ctx = cv.getContext('2d');
  const A = '$accent', A2 = '$accent2', ARGB = '$a_rgb', A2RGB = '$a2_rgb';
  let W = 0, H = 0, DPR = 1, horizon = 0, stars = [], petals = [], ridges = [];
  const rnd = (a, b) => a + Math.random() * (b - a);
  function resize() {
    DPR = Math.min(2, window.devicePixelRatio || 1); W = window.innerWidth; H = window.innerHeight;
    cv.width = Math.round(W * DPR); cv.height = Math.round(H * DPR); ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    horizon = Math.round(H * 0.62); buildScene();
  }
  function buildScene() {
    stars = []; const n = Math.round((W * H) / 9000);
    for (let i = 0; i < n; i++) stars.push({ x: Math.random() * W, y: Math.random() * horizon * 0.8, r: rnd(0.5, 1.8), p: Math.random() * 6.28, s: rnd(0.5, 1.6),
      c: Math.random() < 0.35 ? ARGB : (Math.random() < 0.5 ? A2RGB : '255,255,255') });
    ridges = [];
    const mk = (baseY, amp, color, seed) => {
      let s = seed; const rand = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
      const pts = [[0, H]]; const peaks = 22;
      for (let i = 0; i <= peaks; i++) { const x = (W * i) / peaks, frac = Math.abs(x - W / 2) / (W / 2);
        pts.push([x, baseY - amp * (0.35 + 0.65 * rand()) * (0.45 + 0.55 * frac)]); }
      pts.push([W, H]); ridges.push({ pts, color });
    };
    mk(horizon + H * 0.008, H * 0.16, '$mount1', 1234); mk(horizon + H * 0.024, H * 0.105, '$mount2', 4321);
    petals = []; for (let i = 0; i < 26; i++) petals.push(newPetal(true));
  }
  function newPetal(any) {
    return { x: any ? Math.random() * W : -30, y: any ? Math.random() * H * 0.9 : Math.random() * H * 0.4, s: rnd(0.6, 1.5), vx: rnd(18, 55), vy: rnd(8, 28),
      rot: rnd(0, 6.28), vr: rnd(-1.5, 1.5), a: rnd(0.25, 0.65), ph: rnd(0, 6.28) };
  }
  function draw(t) {
    const time = t / 1000;
    const sky = ctx.createLinearGradient(0, 0, 0, horizon);
    sky.addColorStop(0, '$sky0'); sky.addColorStop(0.55, '$sky1'); sky.addColorStop(0.82, '$sky2'); sky.addColorStop(1, '$sky3');
    ctx.fillStyle = sky; ctx.fillRect(0, 0, W, horizon + 1);
    for (const s of stars) { const tw = 0.55 + 0.45 * Math.sin(time * s.s + s.p); ctx.fillStyle = `rgba(${s.c},${tw})`; ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.2832); ctx.fill(); }
    const cx = W / 2, cy = horizon - H * 0.16, R = Math.min(W, H) * 0.23;
    const glow = ctx.createRadialGradient(cx, cy, R * 0.3, cx, cy, R * 2.2);
    glow.addColorStop(0, 'rgba($glow_rgb,0.38)'); glow.addColorStop(1, 'rgba($glow_rgb,0)');
    ctx.fillStyle = glow; ctx.fillRect(cx - R * 2.3, cy - R * 2.3, R * 4.6, R * 4.6);
    ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, R, 0, 6.2832); ctx.clip();
    const sg = ctx.createLinearGradient(0, cy - R, 0, cy + R); sg.addColorStop(0, '$sun1'); sg.addColorStop(0.5, '$sun2'); sg.addColorStop(1, '$sun3');
    ctx.fillStyle = sg; ctx.fillRect(cx - R, cy - R, R * 2, R * 2);
    const off = (time * 14) % (R * 0.34);
    for (let i = 0; i < 9; i++) { const y = cy + R * 0.18 + i * R * 0.13 + off * 0.35; ctx.fillStyle = '$cut'; ctx.fillRect(cx - R, y, R * 2, 4 + i * 1.6); }
    ctx.restore();
    for (const r of ridges) { ctx.fillStyle = r.color; ctx.beginPath(); ctx.moveTo(r.pts[0][0], r.pts[0][1]); for (const p of r.pts) ctx.lineTo(p[0], p[1]); ctx.closePath(); ctx.fill(); }
    const gg = ctx.createLinearGradient(0, horizon, 0, H); gg.addColorStop(0, '$ground1'); gg.addColorStop(1, '$ground2');
    ctx.fillStyle = gg; ctx.fillRect(0, horizon, W, H - horizon);
    const vx = W / 2, vy = horizon + 4;
    ctx.save(); ctx.beginPath(); ctx.rect(0, horizon, W, H - horizon); ctx.clip();
    ctx.lineWidth = Math.max(1, H / 700); ctx.strokeStyle = `rgba(${A2RGB},0.55)`; ctx.shadowColor = A2; ctx.shadowBlur = 10;
    for (let i = -24; i <= 24; i++) { ctx.beginPath(); ctx.moveTo(vx, vy); ctx.lineTo(vx + i * W * 0.075, H + 40); ctx.stroke(); }
    ctx.strokeStyle = `rgba(${ARGB},0.7)`; ctx.shadowColor = A;
    for (let k = 0; k < 26; k++) { const z = (k + (time * 1.15) % 1) / 26, p = Math.pow(z, 2.25), y = vy + (H - vy) * p; ctx.globalAlpha = Math.min(1, 0.25 + p * 1.4); ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }
    ctx.restore();
    ctx.save(); ctx.shadowColor = A; ctx.shadowBlur = 22; ctx.strokeStyle = '$horizon'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, horizon); ctx.lineTo(W, horizon); ctx.stroke(); ctx.restore();
    for (const p of petals) {
      p.ph += 0.02; p.x += p.vx * 0.016 + Math.sin(p.ph) * 0.6; p.y += p.vy * 0.016 + Math.cos(p.ph * 0.7) * 0.3; p.rot += p.vr * 0.016;
      if (p.x > W + 30 || p.y > H + 30) Object.assign(p, newPetal(false));
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.rot); ctx.scale(p.s, p.s); ctx.fillStyle = `rgba(${'$petal_rgb'},${p.a})`;
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(9, -7, 18, 0, 0, 7); ctx.bezierCurveTo(-9, 3, -6, -3, 0, 0); ctx.fill(); ctx.restore();
    }
    const vg = ctx.createRadialGradient(W / 2, H / 2, H * 0.35, W / 2, H / 2, Math.max(W, H) * 0.75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, '$vig'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    requestAnimationFrame(draw);
  }
  window.addEventListener('resize', resize); resize(); requestAnimationFrame(draw);
})();
</script></body></html>
""")


def palette(theme: dict) -> dict:
    g = themes.glass_rgb(theme)
    a, a2 = themes.hex_to_rgb(theme["accent"]), themes.hex_to_rgb(theme["accent2"])
    rgb = lambda t: ",".join(str(int(x)) for x in t)
    white = (255, 255, 255)
    common = dict(accent=theme["accent"], accent2=theme["accent2"], a_rgb=rgb(a), a2_rgb=rgb(a2))
    if theme["mode"] == "light":
        # Pastel daylight variant (e.g. Sakura Glass): soft blue -> blush -> pastel pink, lilac ridges, blush grid
        return dict(
            **common,
            sky0=themes.rgb_to_hex(themes.mix(g, a, 0.24)),
            sky1=themes.rgb_to_hex(themes.mix(white, a2, 0.22)),
            sky2=themes.rgb_to_hex(themes.mix(white, a2, 0.50)),
            sky3=theme["accent2"],
            sun1=themes.rgb_to_hex(themes.mix(white, a2, 0.28)),
            sun2=themes.rgb_to_hex(themes.mix(a2, white, 0.14)),
            sun3=themes.rgb_to_hex(themes.mix(white, (255, 214, 140), 0.62)),
            cut=themes.rgb_to_hex(themes.mix(a2, white, 0.42)),
            mount1=themes.rgb_to_hex(themes.mix(a, white, 0.60)),
            mount2=themes.rgb_to_hex(themes.mix(themes.mix(a, a2, 0.55), white, 0.40)),
            ground1=themes.rgb_to_hex(themes.mix(a2, white, 0.48)),
            ground2=themes.rgb_to_hex(themes.mix(themes.mix(a, a2, 0.60), white, 0.36)),
            horizon=themes.rgba(themes.mix(a2, white, 0.12), 0.95),
            petal_rgb=rgb(themes.mix(a2, white, 0.08)),
            glow_rgb=rgb(a2),
            vig="rgba(92, 52, 110, 0.20)",
        )
    return dict(
        **common,
        sky0=themes.rgb_to_hex(themes.mix(g, (5, 3, 20), 0.45)),
        sky1=themes.rgb_to_hex(themes.scale(themes.mix(g, a2, 0.12), 0.9)),
        sky2=themes.rgb_to_hex(themes.mix(g, a, 0.38)),
        sky3=theme["accent"],
        sun1=theme["accent"], sun2=themes.rgb_to_hex(themes.mix(a, (255, 170, 120), 0.38)),
        sun3=themes.rgb_to_hex(themes.mix(a, (255, 215, 150), 0.62)),
        cut=themes.rgb_to_hex(themes.scale(g, 0.5)),
        mount1=themes.rgb_to_hex(themes.scale(g, 0.92)), mount2=themes.rgb_to_hex(themes.scale(g, 0.66)),
        ground1=themes.rgb_to_hex(themes.scale(g, 0.8)), ground2=themes.rgb_to_hex(themes.scale(g, 0.42)),
        horizon=themes.rgba(themes.mix(a, (255, 255, 255), 0.15), 0.9),
        petal_rgb=rgb(themes.mix(a, (255, 255, 255), 0.25)),
        glow_rgb=rgb(a),
        vig="rgba(4, 3, 16, 0.55)",
    )


def folder_name(theme: dict) -> str:
    return f"Abyss_{theme['id']}_{theme['key']}"


def html_for(theme: dict) -> str:
    v = palette(theme)
    v["title"] = f"Abyss {theme['id']} - {theme['name']}"
    return HTML.safe_substitute(v)


def project_json(theme: dict) -> str:
    return json.dumps({
        "contentrating": "Everyone",
        "description": f"Animated {theme['name']} synthwave sunset (Abyss's Desktop Overhaul).",
        "file": "index.html",
        "general": {"properties": {}, "supportsaudioprocessing": False},
        "preview": "preview.jpg",
        "tags": ["Anime", "Sci-Fi", "Relaxing"],
        "title": f"Abyss {theme['id']} - {theme['name']}",
        "type": "web",
    }, indent=2)


def we_myprojects() -> Path | None:
    for p in (Path(r"C:\Program Files (x86)\Steam\steamapps\common\wallpaper_engine\projects\myprojects"),
              Path(r"C:\Program Files\Steam\steamapps\common\wallpaper_engine\projects\myprojects")):
        if p.is_dir():
            return p
    return None


def we_exe() -> Path | None:
    for p in (Path(r"C:\Program Files (x86)\Steam\steamapps\common\wallpaper_engine\wallpaper32.exe"),
              Path(r"C:\Program Files\Steam\steamapps\common\wallpaper_engine\wallpaper32.exe")):
        if p.is_file():
            return p
    return None


def install_all(log=None) -> bool:
    """Copy all 12 generated web wallpapers (assets/wallpaper_engine/<key>/) into Wallpaper Engine myprojects."""
    base = we_myprojects()
    src_root = util.ASSETS / "wallpaper_engine"
    if not base:
        return False
    n = 0
    for t in themes.THEMES:
        src = src_root / t["key"]
        if not src.is_dir():
            continue
        dst = util.ensure_dir(base / folder_name(t))
        for f in ("index.html", "project.json", "preview.jpg"):
            if (src / f).is_file():
                shutil.copy2(src / f, dst / f)
        n += 1
    if log:
        log(f"{n} Wallpaper-Engine-Web-Wallpaper installiert (myprojects/Abyss_XX_*).")
    return n > 0


def open_in_we(theme: dict) -> bool:
    exe, base = we_exe(), we_myprojects()
    if not exe or not base:
        return False
    proj = base / folder_name(theme) / "project.json"
    if not proj.is_file():
        return False
    try:
        subprocess.run([str(exe), "-control", "openWallpaper", "-file", str(proj)], timeout=30, capture_output=True)
        return True
    except Exception:
        return False
