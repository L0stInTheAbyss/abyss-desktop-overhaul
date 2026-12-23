"""Live theme switcher: accent, YASB bar, Files, Terminal, cursors and Wallpaper Engine wallpaper."""
from __future__ import annotations

import json
import subprocess
import time

from . import cursors, extras, files_app, registry, themes, util, wallpapers, yasb


def _files_recolor(theme: dict):
    sp = files_app.settings_path()
    if not sp or not sp.exists():
        return False
    try:
        data = json.loads(sp.read_text(encoding="utf-8"))
        data.update(themes.files_colors(theme))
        data["AppThemeMode"] = "Dark" if theme["mode"] == "dark" else "Light"
        sp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return True
    except Exception:
        return False


def _yasb_recolor(theme: dict, log=None):
    try:
        yasb.backup(log)
        util.ensure_dir(yasb.CONFIG_DIR)
        yasb.CONFIG_YAML.write_text(yasb.config_yaml_text(), encoding="utf-8")
        yasb.STYLES_CSS.write_text(yasb.render_styles(theme), encoding="utf-8")
        yc = yasb.find_yasbc()
        if yc:
            subprocess.run([str(yc), "reload"], capture_output=True, timeout=30)
        time.sleep(1.5)
        return True
    except Exception as e:
        if log:
            log(f"YASB: {e}")
        return False


def apply_theme(theme: dict, log=None) -> dict:
    """Switch the whole desktop to a theme preset. Returns per-part results."""
    res = {}
    try:
        registry.apply(theme, log)
        res["accent"] = True
    except Exception as e:
        res["accent"] = False
        if log:
            log(f"Akzent: {e}")
    res["yasb"] = _yasb_recolor(theme, log)
    res["files"] = _files_recolor(theme)
    try:
        extras.terminal(theme, log)
        res["terminal"] = True
    except Exception as e:
        res["terminal"] = False
    try:
        res["cursors"] = bool(cursors.install(theme, None))
    except Exception:
        res["cursors"] = False
    try:
        res["wallpaper"] = wallpapers.open_in_we(theme)
    except Exception:
        res["wallpaper"] = False
    # remember current theme
    util.save_json(util.DATA_DIR / "current_theme.json", {"theme": theme["key"], "id": theme["id"], "time": time.strftime("%Y-%m-%d %H:%M:%S")})
    if log:
        log(f"Theme aktiv: {theme['id']} · {theme['name']}  (Akzent {'OK' if res['accent'] else '-'}, YASB {'OK' if res['yasb'] else '-'}, "
            f"Files {'OK' if res['files'] else '-'}, Terminal {'OK' if res['terminal'] else '-'}, Cursor {'OK' if res['cursors'] else '-'}, "
            f"Wallpaper {'OK' if res['wallpaper'] else '-'})")
    return res
