"""Windhawk (https://windhawk.net) + five official styler mods, compiled from pinned sources.

The mod sources are fetched from ramensoftware/windhawk-mods (pinned commit) and compiled
locally with Windhawk's bundled clang during the elevated phase. Nothing is patched in
Windows system files - everything is reversible by deleting the mod keys.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from . import themes, util

PINNED_COMMIT = "10366d1d2d9742804b5424d96451671b1ba42248"
RAW = f"https://raw.githubusercontent.com/ramensoftware/windhawk-mods/{PINNED_COMMIT}/mods"

MODS = [
    ("windows-11-taskbar-styler", "TintedGlass", "common"),
    ("windows-11-start-menu-styler", "TintedGlass", "common"),
    ("windows-11-file-explorer-styler", "TintedGlass", "common"),
    ("windows-11-notification-center-styler", "TintedGlass", "notification"),
    ("windows-11-settings-styler", "Translucent_Settings11", "plain"),
    ("window-border-customizer", "", "border"),
]


def _argb(alpha, rgb):
    return "#%02X%02X%02X%02X" % (alpha, rgb[0], rgb[1], rgb[2])


def border_settings(theme: dict):
    """Clean, theme-coloured window borders for every app (DWM-level, no per-process injection)."""
    a = themes.hex_to_rgb(theme["accent"])
    a2 = themes.hex_to_rgb(theme["accent2"])
    mid = themes.mix(a, a2, 0.5)
    normal, focus_u = _argb(0xBA, a), _argb(0x5A, mid)
    maxi, maxi_u = _argb(0x8C, a), _argb(0x3A, a2)
    menu, tip = _argb(0x99, a2), _argb(0x80, a2)
    extra = []
    for key, val in [
        ("normal_window_border.enable_custom_border", 1), ("normal_window_border.enable_unfocused", 1),
        ("maximized_window_border.show_custom_border", 1), ("maximized_window_border.enable_unfocused", 1),
        ("context_menu_border.enable_custom_border", 1), ("tooltip_border.enable_custom_border", 1),
    ]:
        extra.append({"name": key, "value": val, "type": "dword"})
    for key, val in [
        ("normal_window_border.color", normal), ("normal_window_border.dark_color", normal),
        ("normal_window_border.unfocused_color", focus_u), ("normal_window_border.unfocused_dark_color", focus_u),
        ("maximized_window_border.color", maxi), ("maximized_window_border.dark_color", maxi),
        ("maximized_window_border.unfocused_color", maxi_u), ("maximized_window_border.unfocused_dark_color", maxi_u),
        ("context_menu_border.color", menu), ("context_menu_border.dark_color", menu),
        ("tooltip_border.color", tip), ("tooltip_border.dark_color", tip),
    ]:
        extra.append({"name": key, "value": val, "type": "sz"})
    return extra


def _hex(rgb):
    return "%02X%02X%02X" % tuple(rgb)


def start_menu_styles(theme: dict):
    """Custom Start menu look: diagonal glass -> accent2 -> accent gradient on the Start panel."""
    g = themes.glass_rgb(theme)
    a2 = themes.hex_to_rgb(theme["accent2"])
    a = themes.hex_to_rgb(theme["accent"])
    c1 = "#CC" + _hex(g)
    c2 = "#B0" + _hex(themes.mix(g, a2, 0.32))
    c3 = "#C4" + _hex(themes.mix(g, a, 0.42))
    brush = ('<LinearGradientBrush StartPoint="0,0" EndPoint="1,1">'
             f'<GradientStop Color="{c1}" Offset="0.0"/>'
             f'<GradientStop Color="{c2}" Offset="0.55"/>'
             f'<GradientStop Color="{c3}" Offset="1.0"/>'
             '</LinearGradientBrush>')
    radius = max(6, int(theme["radius"]))
    return [{
        "target": "Border#AppBorder, Border#AccentAppBorder",
        "styles": [f"Background:={brush}", "BorderThickness=0", f"CornerRadius={radius}"],
    }]


def build_payload(theme: dict) -> dict:
    tint = themes.windhawk_tint(theme)
    mods = []
    for mod_id, th, kind in MODS:
        if kind == "common":
            consts = [f"CommonBgBrush={tint}"]
        elif kind == "notification":
            consts = [f"Base={tint}", f'Accent=<SolidColorBrush Color="{theme["accent"]}" Opacity="1" />']
        else:
            consts = []
        ctrl = start_menu_styles(theme) if mod_id == "windows-11-start-menu-styler" else []
        extra = border_settings(theme) if kind == "border" else []
        if mod_id in ("windows-11-taskbar-styler", "windows-11-file-explorer-styler"):
            # block other XAML diagnostics consumers (TranslucentTB, ExplorerBlurMica, ...) instead of prompting
            extra = extra + [{"name": "xamlDiagnosticsHandling", "value": "block", "type": "sz"}]
        mods.append({
            "id": mod_id,
            "source_url": f"{RAW}/{mod_id}.wh.cpp",
            "theme": th,
            "constants": consts,
            "controlStyles": ctrl,
            "extra": extra,
        })
    return {"mods": mods, "theme": theme["name"]}


def install(theme: dict, log=None) -> bool:
    tmp = util.ensure_dir(util.DATA_DIR / "tmp")
    cfg_path = tmp / "windhawk_config.json"
    log_path = tmp / "windhawk_phase.log"
    script_path = tmp / "elevated_windhawk.ps1"
    shutil.copy2(util.ASSETS / "scripts" / "elevated_windhawk.ps1", script_path)
    util.save_json(cfg_path, build_payload(theme))
    if log:
        log(f"Windhawk: {len(MODS)} Mods (Styler + Fenster-Ränder) werden aus offiziellen Quellen kompiliert (Theme-Tint {themes.glass_rgb(theme)}).")
    ok = util.run_elevated_ps(script_path, args=f'-ConfigPath "{cfg_path}" -LogPath "{log_path}"',
                              log_path=log_path, log=log, timeout=600)
    if log:
        log("Windhawk-Phase: " + ("OK" if ok else "FEHLGESCHLAGEN (UAC abgebrochen oder Kompilierung fehlgeschlagen)"))
    return ok


def remove_script(log=None) -> bool:
    """Elevated removal of the styler mods (used by --restore)."""
    ps = r'''
param([string]$LogPath)
$marker = '__PHASE_DONE__'
function Log([string]$m) { Add-Content -Path $LogPath -Value $m -Encoding UTF8 }
$ids = @('windows-11-taskbar-styler','windows-11-start-menu-styler','windows-11-file-explorer-styler','windows-11-notification-center-styler','windows-11-settings-styler','window-border-customizer')
$appData = 'C:\ProgramData\Windhawk'
foreach ($id in $ids) {
    Remove-Item ("HKLM:\SOFTWARE\Windhawk\Engine\Mods\" + $id) -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item (Join-Path $appData ("ModsSource\" + $id + '.wh.cpp')) -Force -ErrorAction SilentlyContinue
    Get-ChildItem (Join-Path $appData 'Engine\Mods\64') -Filter ($id + '_*.dll') -ErrorAction SilentlyContinue | Remove-Item -Force -ErrorAction SilentlyContinue
    Log ("entfernt: " + $id)
}
try {
    $p = Get-Content (Join-Path $appData 'userprofile.json') -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($id in $ids) { if ($p.mods -and ($p.mods.PSObject.Properties.Name -contains $id)) { $p.mods.PSObject.Properties.Remove($id) } }
    $p | ConvertTo-Json -Depth 8 | Set-Content (Join-Path $appData 'userprofile.json') -Encoding UTF8
} catch {}
try { Restart-Service -Name Windhawk -Force -ErrorAction SilentlyContinue } catch {}
Start-Sleep -Seconds 2
Get-Process explorer -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 4
if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe }
Log 'Explorer neu gestartet.'
'__PHASE_DONE__ OK' | Add-Content -Path $LogPath -Encoding UTF8
'''
    tmp = util.ensure_dir(util.DATA_DIR / "tmp")
    sp = tmp / "remove_windhawk.ps1"
    lp = tmp / "remove_windhawk.log"
    sp.write_text(ps, encoding="utf-8-sig")
    ok = util.run_elevated_ps(sp, args=f'-LogPath "{lp}"', log_path=lp, log=log, timeout=300)
    if log:
        log("Windhawk-Mods entfernt: " + ("OK" if ok else "nicht abgeschlossen"))
    return ok
