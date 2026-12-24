"""Windhawk (https://windhawk.net) + official mods, compiled from pinned sources.

The mod sources are fetched from ramensoftware/windhawk-mods (pinned commit) and compiled
locally with Windhawk's bundled clang during the elevated phase. Nothing is patched in
Windows system files - everything is reversible by deleting the mod keys.

Mods: Taskbar / Start Menu / File Explorer / Notification Center / Settings stylers,
Window Border Customizer, Translucent Task Manager, Task Manager Tab Slide Animation,
Brave Acrylic + Translucent Windows (scoped to brave.exe).
"""
from __future__ import annotations

import shutil
from pathlib import Path

from . import themes, util

PINNED_COMMIT = "10366d1d2d9742804b5424d96451671b1ba42248"
RAW = f"https://raw.githubusercontent.com/ramensoftware/windhawk-mods/{PINNED_COMMIT}/mods"

MODS = [
    ("windows-11-taskbar-styler", "DockLike", "taskbar"),
    ("windows-11-start-menu-styler", "Raycast", "startmenu"),
    ("windows-11-file-explorer-styler", "TintedGlass", "common"),
    ("windows-11-notification-center-styler", "TintedGlass", "notification"),
    ("windows-11-settings-styler", "Translucent_Settings11", "plain"),
    ("window-border-customizer", "", "border"),
    ("translucent-taskmgr", "", "taskmgr"),
    ("taskmgr-tab-slide-animation", "", "tabs_anim"),
    ("brave-acrylic", "", "brave"),
    ("translucent-windows", "", "brave_backdrop"),
    ("lock-screen-clock-styler", "", "lockclock"),
    ("overhaulded-alt-tab", "", "alttab"),
    ("explorer-tabs-session-saver-revamped", "", "plain"),
    ("explorer-zebra-stripes", "", "zebra"),
    ("explorer-details-better-file-sizes", "", "sizes"),
]


def zebra_settings(theme: dict):
    # Explorer List Zebra Stripes: subtle theme-accent striped rows
    acc = theme["accent"].lstrip("#")
    return [_dw("useSameThemeSettings", 1), _sz("lightColor", acc), _dw("lightAlphaPercent", 6),
            _sz("darkColor", acc), _dw("darkAlphaPercent", 6), _dw("cornerRadius", 8)]


def sizes_settings():
    # Better file sizes in Explorer details: MB/GB for large files, folders stay untouched
    return [_sz("calculateFolderSizes", "disabled"), _dw("sortSizesMixFolders", 1), _sz("disableKbOnlySizes", "1"), _dw("useIecTerms", 0)]


def _argb(alpha, rgb):
    return "#%02X%02X%02X%02X" % (alpha, rgb[0], rgb[1], rgb[2])


def _dw(name, value):
    return {"name": name, "value": int(value), "type": "dword"}


def _sz(name, value):
    return {"name": name, "value": str(value), "type": "sz"}


def taskmgr_settings():
    # Translucent Task Manager: acrylic backdrop for all pages, XAML row font
    return [_dw("backgroundOpacity", 32), _dw("rowFont", 1)]


def tab_anim_settings():
    # Task Manager Tab Slide Animation: smooth slide between Processes/Performance/...
    return [_sz("animation_type", "slide"), _dw("duration_ms", 280), _dw("capture_delay_ms", 140),
            _dw("change_threshold", 2), _dw("slide_vertical", 0)]


def brave_settings():
    # Brave Acrylic: glassy tab strip, toolbar, address bar and native menus; websites keep their own background
    return [_dw("transparentBackground", 1), _dw("transparentToolbar", 1), _dw("transparentAddressBar", 1),
            _dw("transparentPageBackground", 0), _dw("blurMenus", 1), _dw("blurPopups", 1),
            _dw("blurSuggestions", 1), _dw("popupOpacity", 62), _dw("hideNativeCaptionButtons", 1),
            _dw("useOnlineSymbolCache", 1), _dw("allowBraveSymbolServerFallback", 0)]


def alt_tab_settings(theme: dict):
    # OverhauldedWin Alt+Tab: frosted indigo cards, cinematic animation
    g = themes.glass_rgb(theme)
    card = themes.rgb_to_hex(themes.mix(g, (255, 255, 255), 0.06))
    selected = themes.rgb_to_hex(themes.mix(g, themes.hex_to_rgb(theme["accent2"]), 0.22))
    return [_sz("Appearance.Theme", "Dark"), _sz("Appearance.Cards.Normal.Color", card),
            _sz("Appearance.Cards.Selected.Color", selected), _dw("Appearance.Cards.ExpandSelectedWindow", 1),
            _sz("Animation.Style", "Cinematic"), _sz("Background.Mode", "frosted"),
            _dw("Background.FrostedGlass.BlurAmount", theme["blur"]), _sz("Background.FrostedGlass.TintColor", themes.rgb_to_hex(g)),
            _dw("Background.FrostedGlass.TintOpacity", 26), _dw("Background.FrostedGlass.CornerRadius", max(12, int(theme["radius"]) + 8))]


def backdrop_settings(theme: dict):
    # Translucent Windows (scoped to brave.exe): supplies the blur behind Brave's exposed backgrounds
    g = themes.glass_rgb(theme)
    return [_dw("RenderingMod.ThemeBackground", 0), _dw("RenderingMod.SysColors", 0),
            _dw("RenderingMod.AccentColorControls", 0), _dw("FlyoutsEffects", 0),
            _sz("BackgroundEffects.type", "acrylicblur"),
            _sz("BackgroundEffects.AccentBlurBehind", "CC" + _hex(g))]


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


def taskbar_constants(theme: dict):
    """DockLike theme: floating dark-glass dock in the theme glass colour."""
    hx = _hex(themes.glass_rgb(theme))
    return [f'DockBackground=<WindhawkBlur BlurAmount="{theme["blur"]}" TintColor="#{hx}" TintOpacity="0.86" TintSaturation="{theme["sat"]}" NoiseOpacity="0.010" FallbackColor="#E6{hx}" />']


def startmenu_constants(theme: dict):
    """Raycast theme (command-palette style Start menu) tinted in the theme colours."""
    hx = _hex(themes.glass_rgb(theme))
    a = theme["accent"].lstrip("#"); a2 = theme["accent2"].lstrip("#")
    txt = theme["text"].lstrip("#"); mut = theme["muted"].lstrip("#")
    ar, ag, ab = int(a[0:2], 16), int(a[2:4], 16), int(a[4:6], 16)
    return [
        "PaletteWidth=840", "PaletteHeight=680", "PaletteOffsetY=-120", "SearchOffsetY=0", "SearchWidth=840", "PaletteRadius=20", "EdgePadding=12", "RowRadius=10",
        "WebPaletteRadius=20px", "WebRowRadius=10px",
        f'PaletteBackground=<WindhawkBlur BlurAmount="40" TintColor="#{hx}" TintOpacity="0.86" TintSaturation="{theme["sat"]}" NoiseOpacity="0.010" FallbackColor="#E6{hx}" />',
        f'SearchPaletteBackground=<WindhawkBlur BlurAmount="40" TintColor="#{hx}" TintOpacity="0.88" TintSaturation="{theme["sat"]}" NoiseOpacity="0.010" FallbackColor="#EA{hx}" />',
        f"FlyoutBackground=#F0{hx}", f"PaletteBorder=#66{a}", f"DividerBrush=#33{a}",
        f"RowHover=#26{a}", f"RowSelected=#3A{a}", f"RowPressed=#4D{a}",
        f"WebRowHover=rgba({ar},{ag},{ab},0.14)", f"WebRowSelected=rgba({ar},{ag},{ab},0.22)",
        f"WebScrollbar=rgba({ar},{ag},{ab},0.35)",
        f"TextPrimary=#{txt}", f"TextSecondary=#{a2}", f"TextMuted=#{mut}", f"TextIcon=#{a2}", f"AccentColor=#{a}",
    ]


def build_payload(theme: dict) -> dict:
    tint = themes.windhawk_tint(theme)
    mods = []
    for mod_id, th, kind in MODS:
        if kind == "common":
            consts = [f"CommonBgBrush={tint}"]
        elif kind == "taskbar":
            consts = taskbar_constants(theme)
        elif kind == "startmenu":
            consts = startmenu_constants(theme)
        elif kind == "notification":
            consts = [f"Base={tint}", f'Accent=<SolidColorBrush Color="{theme["accent"]}" Opacity="1" />']
        else:
            consts = []
        ctrl = []
        if mod_id == "windows-11-start-menu-styler":
            # keep the search flyout compact (540 px) and titles slightly smaller
            for target in (
                "Cortana.UI.Views.TaskbarSearchPage",
                "Cortana.UI.Views.TaskbarSearchPage > Grid#RootGrid",
                "Cortana.UI.Views.TaskbarSearchPage > Grid#RootGrid > Grid#OuterBorderGrid",
            ):
                ctrl.append({"target": target, "styles": ["Height=540", "MinHeight=540", "MaxHeight=540"]})
            ctrl.append({"target": "TextBlock#Title", "styles": ["FontSize=15"]})
        extra = []
        if kind == "border":
            extra = border_settings(theme)
        elif kind == "taskmgr":
            extra = taskmgr_settings()
        elif kind == "tabs_anim":
            extra = tab_anim_settings()
        elif kind == "brave":
            extra = brave_settings()
        elif kind == "brave_backdrop":
            extra = backdrop_settings(theme)
        elif kind == "alttab":
            extra = alt_tab_settings(theme)
        elif kind == "zebra":
            extra = zebra_settings(theme)
        elif kind == "sizes":
            extra = sizes_settings()
        elif kind == "lockclock":
            # Lock screen clock: cyberpunk HUD style in violet/cyan
            extra = [_sz("clockStyle", "cyberpunk"), _sz("cyberpunkSettings.colorPreset", "violet"),
                     _dw("cyberpunkSettings.showHeaderBar", 1), _dw("showDateCapsule", 1), _dw("hideDefaultWidgets", 1)]
        if mod_id in ("windows-11-taskbar-styler", "windows-11-file-explorer-styler"):
            # block other XAML diagnostics consumers (TranslucentTB, ExplorerBlurMica, ...) instead of prompting
            extra = extra + [{"name": "xamlDiagnosticsHandling", "value": "block", "type": "sz"}]
        entry = {
            "id": mod_id,
            "source_url": f"{RAW}/{mod_id}.wh.cpp",
            "theme": th,
            "constants": consts,
            "controlStyles": ctrl,
            "extra": extra,
        }
        if kind == "brave_backdrop":
            # Translucent Windows would otherwise inject into every process - scope it to brave.exe only
            entry["include"] = ["brave.exe"]
        if mod_id == "explorer-details-better-file-sizes":
            # the mod ships with @include * - limit it to File Explorer
            entry["include"] = ["explorer.exe"]
        mods.append(entry)
    return {"mods": mods, "theme": theme["name"]}


def install(theme: dict, log=None) -> bool:
    tmp = util.ensure_dir(util.DATA_DIR / "tmp")
    cfg_path = tmp / "windhawk_config.json"
    log_path = tmp / "windhawk_phase.log"
    script_path = tmp / "elevated_windhawk.ps1"
    shutil.copy2(util.ASSETS / "scripts" / "elevated_windhawk.ps1", script_path)
    util.save_json(cfg_path, build_payload(theme))
    if log:
        log(f"Windhawk: {len(MODS)} Mods (Styler, Fenster-Ränder, Task-Manager, Brave) werden aus offiziellen Quellen kompiliert (Theme-Tint {themes.glass_rgb(theme)}).")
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
$ids = @('windows-11-taskbar-styler','windows-11-start-menu-styler','windows-11-file-explorer-styler','windows-11-notification-center-styler','windows-11-settings-styler','window-border-customizer','translucent-taskmgr','taskmgr-tab-slide-animation','brave-acrylic','translucent-windows','lock-screen-clock-styler','overhaulded-alt-tab','explorer-tabs-session-saver-revamped','explorer-zebra-stripes','explorer-details-better-file-sizes')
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
