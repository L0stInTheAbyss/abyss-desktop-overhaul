"""Twelve anime-style theme presets with palette helpers.

Every preset defines the accent colours, dark/light mode and glass tint that are
translated into:
  * Windows accent colour + accent palette (registry)
  * Windhawk styler tint (WindhawkBlur TintColor / BlurAmount / TintSaturation)
  * Files (files.community) surface colours
  * YASB status bar stylesheet
  * cursor set (pink/cyan neon style rendered in the theme's accent colours)
"""
from __future__ import annotations

import colorsys


def hex_to_rgb(h: str):
    h = h.lstrip("#")
    if len(h) == 8:
        h = h[2:]
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def mix(c1, c2, t):
    a = hex_to_rgb(c1) if isinstance(c1, str) else c1
    b = hex_to_rgb(c2) if isinstance(c2, str) else c2
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))


def scale(c, f):
    a = hex_to_rgb(c) if isinstance(c, str) else c
    return tuple(max(0, min(255, int(round(x * f)))) for x in a)


def rgba(c, alpha):
    r, g, b = c if not isinstance(c, str) else hex_to_rgb(c)
    return f"rgba({r}, {g}, {b}, {round(alpha, 3)})"


def argb(alpha, rgb):
    r, g, b = rgb
    return f"#{alpha:02X}{r:02X}{g:02X}{b:02X}"


def luminance(c):
    r, g, b = [x / 255.0 for x in (hex_to_rgb(c) if isinstance(c, str) else c)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_text(c):
    """Dark or white text for a coloured pill."""
    return "#1a1030" if luminance(c) > 0.62 else "#ffffff"


# --------------------------------------------------------------------------- presets
# glass = WinUI/WindhawkBlur tint colour as #AARRGGBB (alpha = tint opacity)
THEMES = [
    dict(id="01", key="sakura_glass", name="Sakura Glass", tag="Luftig · verträumt · Pastell",
         desc="Zartes Himmelblau und Weiß, Milchglas-Panels, rosa Sakura-Blütenblätter und sehr runde Ecken. Der freundlichste, weichste Anime-Look.",
         mode="light", accent="#4fa3ff", accent2="#ff9fc4", glass="#D9F6FAFF",
         text="#17335c", muted="#657ea6", blur=20, sat=1.05, radius=16, display="Segoe UI Variable Display"),
    dict(id="02", key="celestial_navy", name="Celestial Navy", tag="Dunkel · elegant · Sternenhimmel",
         desc="Tiefes Mitternachts-Navy mit leuchtend cyanfarbenen Glasrändern und Sternenpartikeln. Der klassische dunkle Anime-Nacht-Look.",
         mode="dark", accent="#5fd4ff", accent2="#9b8cff", glass="#D90B1434",
         text="#e8f2ff", muted="#8ea5d4", blur=22, sat=1.25, radius=12, display="Segoe UI Variable Display"),
    dict(id="03", key="manga_pop", name="Manga Pop", tag="Comic · mutig · Royal Blue",
         desc="Weiße Panels mit kräftigen Royal-Blue-Outlines, Halbton-Punkten und harten Schatten wie im Manga-Panel. Verspielt, grafisch, aufgeräumt.",
         mode="light", accent="#1d4ed8", accent2="#7fb2ff", glass="#F2FFFFFF",
         text="#12224d", muted="#4c6396", blur=12, sat=1.0, radius=6, display="Segoe UI Variable Display"),
    dict(id="04", key="lofi_blue_hour", name="Lofi Blue Hour", tag="Ruhig · cozy · Abendlicht",
         desc="Gedämpftes Indigo und Schieferblau, warme bernsteinfarbene Lampen-Akzente und gemütliche Karten. Wie ein Lo-Fi-Stream am Abend.",
         mode="dark", accent="#ffb35c", accent2="#7aa2ff", glass="#DB1F2744",
         text="#e6ebff", muted="#9aa6cc", blur=20, sat=1.2, radius=12, display="Georgia"),
    dict(id="05", key="kawaii_pastel", name="Kawaii Pastel", tag="Süß · rund · Babyblau/Lavendel",
         desc="Babyblau, Lavendel und Weiß mit Pillen-Buttons, glänzenden runden Kacheln und kleinen Funkel-Sternchen. Sehr weich und rund.",
         mode="light", accent="#b98cff", accent2="#6fc4ff", glass="#D9F3EEFF",
         text="#3b3a6b", muted="#7d7bb0", blur=22, sat=1.05, radius=18, display="Segoe UI Variable Display"),
    dict(id="06", key="neon_tokyo_techwear", name="Neon Tokyo Techwear", tag="Sci-Fi · HUD · präzise",
         desc="Dunkles Schieferblau mit elektrischen Azur-HUD-Linien, Ecken-Markierungen und Schaltkreis-Motiven. Futuristisches Anime-Design mit klaren Kanten.",
         mode="dark", accent="#22a7ff", accent2="#7cf3ff", glass="#DB09111E",
         text="#d5ecff", muted="#7fa3c8", blur=22, sat=1.35, radius=4, display="Steelar"),
    dict(id="07", key="ghibli_sky", name="Ghibli Sky", tag="Aquarell · luftig · Filmfeeling",
         desc="Himmelblau und Weiß, weiche Aquarell-Wolken und sanfte Glastransparenz. Fühlt sich an wie ein handgemalter Anime-Film am Sommermorgen.",
         mode="light", accent="#3d95e6", accent2="#8fcaff", glass="#D9E4F4FF",
         text="#1f4166", muted="#5f84ab", blur=24, sat=1.05, radius=14, display="Georgia"),
    dict(id="08", key="vaporwave_sapphire", name="Vaporwave Sapphire", tag="Neon · 80er · Nacht",
         desc="Saphirblau mit Violett- und Pink-Neon-Glow, glänzenden Reflexionen und Retro-Grid. Stylische 80er-Anime-Neon-Nacht.",
         mode="dark", accent="#ff5bd0", accent2="#35e0ff", glass="#D9120E3F",
         text="#f0ecff", muted="#ada6e8", blur=22, sat=1.45, radius=14, display="Steelar"),
    dict(id="09", key="frosted_crystal", name="Frosted Crystal", tag="Eis · Acryl · minimal",
         desc="Eisweiß und Gletscherblau mit starkem Frosted-Acrylic, Eiskristall-Highlights und feinen Schneeflocken. Kühl, klar und minimalistisch.",
         mode="light", accent="#3f9be6", accent2="#a9dcff", glass="#D9F0FAFF",
         text="#14324c", muted="#5f84a3", blur=24, sat=1.05, radius=14, display="Segoe UI Variable Display"),
    dict(id="10", key="sumie_midnight", name="Sumi-e Midnight", tag="Tusche · Gold · Minimalismus",
         desc="Tiefes Tusche-Navy mit Washi-Papier-Textur, Indigo-Pinselstrichen und dünnen Goldlinien. Ruhiger japanischer Minimalismus.",
         mode="dark", accent="#c9a24b", accent2="#7fa0ff", glass="#E60A1124",
         text="#e9ebf6", muted="#9aa3c2", blur=20, sat=1.1, radius=5, display="Georgia"),
    dict(id="11", key="starlight_idol", name="Starlight Idol", tag="Glamour · Gold · Bühne",
         desc="Royalblau und Weiß mit Champagner-Gold, Funkeln, Sternenglanz und Bühnenlicht-Glow. Der glanzvollste Magical-Girl-Look.",
         mode="dark", accent="#f2d28b", accent2="#8fc1ff", glass="#CC2B49C4",
         text="#ffffff", muted="#d6e2ff", blur=20, sat=1.3, radius=14, display="Georgia"),
    dict(id="12", key="aqua_current", name="Aqua Current", tag="Wasser · frisch · Sommer",
         desc="Ozean-Teal bis Azur mit wellenförmigen Glasrändern, Glanz-Tropfen und frischen Akzenten. Sportlich-leichter Sommer-Anime-Look.",
         mode="dark", accent="#38e0d0", accent2="#4aa8ff", glass="#D907283A",
         text="#e8fdff", muted="#9ccfd2", blur=20, sat=1.3, radius=18, display="Segoe UI Variable Display"),
]

BY_ID = {t["id"]: t for t in THEMES}
BY_KEY = {t["key"]: t for t in THEMES}


def find_theme(value: str):
    """Accept '08', '8', 'vaporwave_sapphire' or 'Vaporwave Sapphire'."""
    if not value:
        return None
    v = str(value).strip()
    if v in BY_ID:
        return BY_ID[v]
    if v.zfill(2) in BY_ID:
        return BY_ID[v.zfill(2)]
    if v.lower() in BY_KEY:
        return BY_KEY[v.lower()]
    for t in THEMES:
        if t["name"].lower() == v.lower():
            return t
    return None


def with_overrides(theme: dict, accent: str | None = None, accent2: str | None = None,
                   blur: int | None = None, tint_alpha: float | None = None) -> dict:
    """Return a copy of a theme with optional user overrides."""
    t = dict(theme)
    if accent:
        t["accent"] = accent.lower()
    if accent2:
        t["accent2"] = accent2.lower()
    if blur is not None:
        t["blur"] = int(blur)
    if tint_alpha is not None:
        g = t["glass"]
        a = max(0x33, min(0xFF, int(round(tint_alpha * 255))))
        t["glass"] = f"#{a:02X}{g[3:]}"
    return t


# --------------------------------------------------------------------------- derived values
def accent_values(theme: dict):
    """Windows accent registry values (ABGR dword, ARGB dword, 32-byte palette)."""
    r, g, b = hex_to_rgb(theme["accent"])
    accent_abgr = (0xFF << 24) | (b << 16) | (g << 8) | r
    accent_argb = (0xC4 << 24) | (r << 16) | (g << 8) | b
    dark_pink = scale((r, g, b), 0.64)
    start_abgr = (0xFF << 24) | (dark_pink[2] << 16) | (dark_pink[1] << 8) | dark_pink[0]
    shades = [
        mix((r, g, b), (255, 255, 255), 0.55),
        mix((r, g, b), (255, 255, 255), 0.36),
        mix((r, g, b), (255, 255, 255), 0.16),
        (r, g, b),
        scale((r, g, b), 0.88),
        scale((r, g, b), 0.64),
        scale((r, g, b), 0.38),
        hex_to_rgb(theme["accent2"]),
    ]
    palette = bytes(c for (rr, gg, bb) in shades for c in (rr, gg, bb, 0))
    return dict(accent_abgr=accent_abgr, accent_argb=accent_argb, start_abgr=start_abgr, palette=palette)


def glass_rgb(theme: dict):
    return hex_to_rgb(theme["glass"])


def windhawk_tint(theme: dict):
    """WindhawkBlur string for the styler mods (CommonBgBrush / Base)."""
    a = int(theme["glass"][1:3], 16)
    r, g, b = glass_rgb(theme)
    tint = f"#{a:02X}{r:02X}{g:02X}{b:02X}"
    return f'<WindhawkBlur BlurAmount="{theme["blur"]}" TintColor="{tint}" TintSaturation="{theme["sat"]}"/>'


def files_colors(theme: dict):
    """Files (files.community) surface colours as #AARRGGBB."""
    g = glass_rgb(theme)
    acc2 = hex_to_rgb(theme["accent2"])
    if theme["mode"] == "dark":
        side = scale(g, 0.82)
        bar = mix(g, acc2, 0.08)
        sec = mix(g, acc2, 0.14)
    else:
        side = scale(g, 0.94)
        bar = mix(g, (255, 255, 255), 0.35)
        sec = mix(g, acc2, 0.10)
    return {
        "AppThemeBackgroundColor": argb(0xE6, g),
        "AppThemeAddressBarBackgroundColor": argb(0xE0, bar),
        "AppThemeToolbarBackgroundColor": argb(0xE0, bar),
        "AppThemeSidebarBackgroundColor": argb(0xE8, side),
        "AppThemeFileAreaBackgroundColor": argb(0xCC, g),
        "AppThemeFileAreaSecondaryBackgroundColor": argb(0xB3, sec),
        "AppThemeInfoPaneBackgroundColor": argb(0xE8, side),
    }


def yasb_vars(theme: dict):
    """All values needed by the YASB stylesheet template."""
    g = glass_rgb(theme)
    a = theme["accent"]
    a2 = theme["accent2"]
    dark = theme["mode"] == "dark"
    text = theme["text"]
    muted = theme["muted"]
    if dark:
        bg1, bg2, bg3 = mix(g, (255, 255, 255), 0.08), scale(g, 0.78), mix(g, (255, 255, 255), 0.05)
        w_bg = rgba((255, 255, 255), 0.045)
        w_bd = rgba(mix(a, a2, 0.5), 0.20)
        menu_bg = rgba(scale(g, 0.62), 0.97)
        menu_bd = rgba(a, 0.72)
        accent_soft = rgb_to_hex(mix(a, (255, 255, 255), 0.32))
        dim_hex = rgb_to_hex(mix(muted, text, 0.25))
        pill_text = contrast_text(a)
        pill_text_hover = contrast_text(a2)
    else:
        bg1, bg2, bg3 = mix(g, (255, 255, 255), 0.25), g, mix(g, (255, 255, 255), 0.15)
        w_bg = rgba((255, 255, 255), 0.42)
        w_bd = rgba(a, 0.20)
        menu_bg = rgba(mix(g, (255, 255, 255), 0.35), 0.98)
        menu_bd = rgba(a, 0.60)
        accent_soft = rgb_to_hex(mix(a, (255, 255, 255), 0.25))
        dim_hex = rgb_to_hex(scale(mix(muted, text, 0.15), 0.92))
        pill_text = contrast_text(a)
        pill_text_hover = contrast_text(a2)
    r = theme["radius"]
    return {
        "accent": a, "accent2": a2, "accent_soft": accent_soft, "pill_text": pill_text,
        "pill_text_hover": pill_text_hover,
        "text": text, "muted": muted, "dim": dim_hex,
        "bar_bg1": rgba(bg1, 0.94), "bar_bg2": rgba(bg2, 0.96), "bar_bg3": rgba(bg3, 0.94),
        "bar_border": rgba(a, 0.55),
        "widget_bg": w_bg, "widget_bd": w_bd, "widget_hover": rgba(a, 0.22), "widget_hover_bd": rgba(a, 0.78),
        "menu_bg": menu_bg, "menu_bd": menu_bd, "menu_hover": rgba(a, 0.24),
        "menu_sep": rgba(mix(a, a2, 0.5), 0.28),
        "font_display": theme["display"], "font_main": "Segoe UI Variable",
        "r_widget": f"{max(5, r - 2)}px", "r_pill": "999px" if r >= 12 else f"{r}px",
        "r_menu": f"{max(6, r)}px",
        "home_grad1": rgba(a, 0.92), "home_grad2": rgba(mix(a, a2, 0.55), 0.92),
        "home_grad1_h": rgba(a2, 0.92), "home_grad2_h": rgba(mix(a2, (255, 255, 255), 0.25), 0.92),
        "home_bd": rgba(mix(a, (255, 255, 255), 0.45), 0.8),
        "logo_star": "#fff6bf" if dark else "#ffffff",
    }
