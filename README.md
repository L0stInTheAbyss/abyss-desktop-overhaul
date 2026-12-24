# ✦ Abyss's Desktop Overhaul

[![Release](https://img.shields.io/github/v/release/L0stInTheAbyss/abyss-desktop-overhaul?style=for-the-badge&logo=github&color=22a7ff)](https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/latest)
[![Windows 11](https://img.shields.io/badge/Windows-11-7cf3ff?style=for-the-badge&logo=windows11&logoColor=white)](#requirements)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-ffd43b?style=for-the-badge&logo=python&logoColor=1a1030)](#requirements)
[![License MIT](https://img.shields.io/badge/License-MIT-9b8cff?style=for-the-badge)](LICENSE)
[![Safe & reversible](https://img.shields.io/badge/Safe%20%26%20reversible-no%20system%20patches-2ea043?style=for-the-badge)](#rollback)

**One installer. 12 anime themes. Pick what you want.**

A configurable, open-source Windows 11 overhaul: glassy custom taskbar & Start menu, a
**YASB top bar**, **Files** file manager with sorting superpowers, **Sortier-Tools**, neon
cursors, clean rounded window borders in your theme colour and a matching Windows accent
palette. Nothing in `C:\Windows` is patched – everything lives in `HKCU`, Windhawk and
per-user apps, so it is fully reversible.

![Neon Tokyo Techwear – UI mockup](docs/screenshots/theme-06.png)

> UI mockup of preset **06 Neon Tokyo Techwear** (dark, Steelar display font). The current showcase look **A Lonely Winter** (v1.11.0) refines this into a cold night-navy / glacier-blue / frost-white palette matched to the icy mountain & white snow-tree wallpaper - dark mode only, no light mode.

---

## 🎬 Video

[![Watch the trailer](https://img.shields.io/badge/▶%20Watch%20trailer-MP4%201%3A21-ff5bd0?style=for-the-badge&logo=github)](https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/download/v1.15.1/abyss-desktop-overhaul-trailer.mp4)

A 1:21 min promo trailer in **English** (1920×1080, built from the 12 theme previews and feature
slides, with a synthesized synthwave loop) is available as
[`docs/promo/abyss-desktop-overhaul-trailer.mp4`](docs/promo/abyss-desktop-overhaul-trailer.mp4)
and as a release asset. YouTube title, description, tags & chapters are ready to copy in
[`docs/youtube.md`](docs/youtube.md).

---

## 🎨 The 12 themes

Every preset changes: accent colour + Windows accent palette, dark/light mode, glass tint &
blur for Windhawk (taskbar / Start / Explorer / notifications / Settings), the Start menu
gradient, window borders, Files colours, YASB bar stylesheet, and its own cursor set.

| # | Theme | Mood | Preview |
|---|-------|------|---------|
| 01 | **Sakura Glass** | Light · sky blue + sakura pink · milky glass | ![Sakura Glass](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-01.png) |
| 02 | **Celestial Navy** | Dark · midnight navy + cyan stars | ![Celestial Navy](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-02.png) |
| 03 | **Manga Pop** | Light · white + royal blue comic panels | ![Manga Pop](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-03.png) |
| 04 | **Lofi Blue Hour** | Dark · indigo + warm amber lamp | ![Lofi Blue Hour](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-04.png) |
| 05 | **Kawaii Pastel** | Light · baby blue + lavender, pills & sparkles | ![Kawaii Pastel](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-05.png) |
| 06 | **Neon Tokyo Techwear** | Dark · slate + electric azure HUD | ![Neon Tokyo Techwear](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-06.png) |
| 07 | **Ghibli Sky** | Light · watercolour clouds & sky | ![Ghibli Sky](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-07.png) |
| 08 | **Vaporwave Sapphire** | Dark · sapphire + pink/cyan neon | ![Vaporwave Sapphire](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-08.png) |
| 09 | **Frosted Crystal** | Light · ice white + glacier blue acrylic | ![Frosted Crystal](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-09.png) |
| 10 | **Sumi-e Midnight** | Dark · ink navy, gold lines, minimal | ![Sumi-e Midnight](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-10.png) |
| 11 | **Starlight Idol** | Dark · royal blue + champagne gold stage | ![Starlight Idol](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-11.png) |
| 12 | **Aqua Current** | Dark · teal/azure waves, fresh & sporty | ![Aqua Current](https://raw.githubusercontent.com/L0stInTheAbyss/abyss-desktop-overhaul/main/docs/screenshots/theme-12.png) |

*The 12 preview cards are rendered UI mockups (start menu, taskbar, file manager in each style).
Open [`docs/gallery.html`](docs/gallery.html) for the interactive live gallery.*

---

## ✨ Features

| Component | What it does |
|---|---|
| **accent** | Windows accent colour + 8-shade accent palette, dark/light mode, transparency, DWM colourisation, centred taskbar |
| **windhawk** | Installs [Windhawk](https://windhawk.net) and compiles **15 official mods** from pinned sources: **Taskbar Styler**, **Start Menu Styler** (diagonal glass → accent2 → accent gradient), **File Explorer Styler**, **Notification Center Styler**, **Settings Styler**, **Window Border Customizer** (clean rounded theme-coloured borders for normal, maximized & unfocused windows, menus & tooltips), **Translucent Task Manager** (acrylic Task Manager on all pages, XAML row font), **Task Manager Tab Slide Animation**, **Brave Acrylic** + **Translucent Windows** (scoped to `brave.exe`: glassy Brave tab strip, toolbar & address bar, blurred native menus; web pages stay opaque), **Lock Screen Clock Styler** (cyberpunk HUD clock on the lock screen), **OverhauldedWin Alt+Tab** (frosted indigo card switcher with cinematic animation), **Explorer Tabs Session Saver Revamped** (restore Explorer tabs), **Explorer List Zebra Stripes** (theme-accent striped rows) and **Better file sizes in Explorer details** (MB/GB, scoped to explorer.exe). |
| **yasb** | [YASB](https://github.com/amnweb/yasb) top bar with generated stylesheet: logo/home menu (Files, Brave, Steam, Terminal, Sortier-Tools, Wallpaper Engine, folders, Settings), quick launcher (`Alt+Space`), active window, weather (Open-Meteo), media controls, native audio visualizer, clock/calendar, CPU, RAM, disk, traffic, volume, systray, power menu + autostart |
| **files** | [Files](https://files.community) (files.community): Acrylic backdrop, theme surface colours, Segoe UI Variable, **Details view**, folders first, filter bar, sort toolbar, **Alt+1…0 shortcuts** for Name / Date / Size / Type / direction / folders-first / files-first / mixed / dual-pane / filter; **"In Files öffnen"** context menu for folders; system cleanup (Start recommendations, Explorer history) |
| **sortier** | **Sortier-Tools**: sort a folder by file type or date (YYYY-MM), top 25 biggest files, duplicate finder (MD5 → `_Duplikate`), remove empty folders, undo – with preview & confirmation. Desktop shortcut + context menu for folders and folder backgrounds (**also visible in Files → “Show more options”**) |
| **cursors** | 15 hand-built `.cur` cursors per theme (arrow, hand, I-beam, wait, crosshair, resize arrows, pen, no…) in accent/secondary neon colours |
| **steelar** | [Steelar](https://www.1001fonts.com/steelar-font.html) display font (free for personal use) for logo & clock |
| **terminal** | Windows Terminal: theme color scheme, acrylic + Mica tabs, Oh My Posh powerline prompt and a Fastfetch banner (Windows logo in pink/cyan + system info) in new tabs |
| **lockscreen** | Synthwave lock screen image (`Pictures\Lockscreen`) + HUD clock on the lock screen |
| **spotify** | [Spicetify](https://spicetify.app) theme `VaporwaveSapphire` for Spotify (colors + CSS) |
| **discord** | Vencord theme (indigo glass, pink/cyan accents) in `%APPDATA%\Vencord\themes`, enabled automatically |
| **wallpaper** | **12 animated Wallpaper Engine web wallpapers** – one per theme palette (sunset, moving neon grid, stars, sakura petals) in `projects\myprojects\Abyss_XX_*` |
| **switcher** | **Abyss Theme Switcher** desktop shortcut (GUI + CLI): switch all 12 themes live – accent, YASB bar, Files, Terminal, cursors & Wallpaper Engine wallpaper |
| **screensaver** | **Misty Pines Screensaver** (`AbyssVaporwave.scr`): deep-blue misty night sky, pale moon, dark pine ridges, glowing snow motes, big Steelar clock + date; 10 min idle |

### Bonus setup (showcase machine – current look: A Lonely Winter)
- **Rainmeter "Mond"** widgets (clock, weather, player, recycle bin) tuned to A Lonely Winter: white Steelar clock centred above the snow scene, frost-blue media controls
- **10-piece A Lonely Winter icon pack**: `scripts/make_icons.py` (This PC, Recycle Bin, Documents, Downloads, Music, Pictures, Videos, Network, Control Panel; per-user, backed up)
- **VS Code / Cursor themes**: "Abyss Lonely Winter" (night navy / glacier blue, current look) in `extras/vscode/abyss-lonely-winter/`, plus "Abyss Misty Pines", "Abyss Sakura" and "Abyss Vaporwave"
- **Companion apps**: Twinkle Tray (monitor brightness), EarTrumpet (per-app volume mixer), ModernFlyouts (modern OSDs), Microsoft PowerToys
- **Steam Millennium v3.8.0 + Abyss A Lonely Winter skin (polished)**: `assets/steam/quick.css` - deep night-navy library, glacier-blue accents, frost-white highlights, translucent glass panes, rounded covers with hover-lift + frost glow, glowing active nav entry, pill inputs, navy dropdowns, glacier-to-frost gradient primary buttons, glass hover states for sidebar rows/menu items, gradient scrollbars
- **Misty Pines Steam startup movie**: `assets/steam/misty_pines_startup.webm` (VP9, 1280x720, 6.8 s, 525 KB) rendered by `scripts/make_startup_movie.py` - drifting fog, glowing snow motes and an animated Steelar "MISTY PINES" title; installed to `Steam\steamui\movies\misty_pines_startup.webm`; install by extracting the official `millennium-v3.8.0-windows-x86_64.zip` into the Steam folder and copying `quick.css` to `Steam\millennium\config\quick.css`
- **Misty Pines animated wallpaper**: custom Wallpaper Engine web project `assets/wallpaper_engine/misty_pines/` (foggy blue pine forest, drifting mist, light rays, glowing snow motes) installed to `myprojects\Abyss_MistyPines`; `scripts/make_misty_pines.py` also renders its preview and the `misty-pines.png` lock-screen image
- **Windows Search without Bing clutter**: `scripts/disable_search_web.py` disables web/cloud suggestions via HKCU policies (backup: `backup\search_web.json`); Start menu (Raycast) keeps its own search bar
- **Files as default file manager**: `scripts/set_files_default.py` registers per-user shell verbs so folders, drives and This PC open in Files (backup: `backup\files_default.json`)
- **Custom Windows chrome**: taskbar uses Windhawk Taskbar Styler theme **DockLike** with a tinted glass dock; Start menu uses the **Raycast** command-palette theme (compact glass panel, theme-coloured accents) - both built from the active theme colours by `windhawk.py`
- **10 Millennium plugins** (details: [`docs/steam-plugins.md`](docs/steam-plugins.md)): Easy SteamGrid (SGDB button), HLTB for Steam, Steam Librarian, Player Count, Achievement Groups (SteamHunters), Collections+, Easy Restart / Reload, Recent Chats, Fullscreen Notifications Fix, Sortium (completion-metric library sorting) - no CS/Dota-only profile plugins; avatar / profile artwork untouched
- **Steam library artwork**: `scripts/steam_grid_covers.py` fills `userdata\<id>\config\grid` with official Steam CDN portraits, heroes and logos for the whole library (SteamGridDB-compatible file layout)

### Start menu, windows & borders

- **Start menu:** glass tint + diagonal theme gradient, rounded corners, theme accent on buttons/highlights – no more default blue.
- **Windows:** clean, thin, rounded **theme-coloured borders** (also when maximized, subtle when unfocused), tinted context-menu and tooltip borders.
- **Task Manager:** translucent acrylic backdrop on every page (Processes, Performance, App history, Startup apps, Users, Details, Services) plus a smooth slide animation when switching tabs – and the same themed window border as everything else.
- **Brave tabs:** acrylic backdrop behind the tab strip, toolbar and address bar, blurred native menus/popups/suggestions; the window keeps the theme-coloured border. (Turn on *Webpage background* in Windhawk → Brave Acrylic if you also want transparent pages.)
- **Explorer:** glassy indigo/theme surfaces for tabs, address bar, command bar, navigation pane and content.

### Requirements

- Windows 11 (x64) – developed & tested on Windows 11 26H2 (build 26300)
- Python 3.10+ (tkinter is included in the python.org installer)
- winget (App Installer) for Windhawk / YASB / Files
- ~500 MB disk, internet for the downloads. One **UAC click** for the Windhawk phase.
- Optional: Wallpaper Engine or your own wallpaper – the installer **never touches your wallpaper**.

---

## 🚀 Quick start

```powershell
git clone https://github.com/L0stInTheAbyss/abyss-desktop-overhaul.git
cd abyss-desktop-overhaul
python installer.py
```

1. Pick one of the **12 themes** (swatches + description shown).
2. Tick the **components** you want (all are selected by default).
3. Optional: override accent/secondary colour, adjust glass blur & opacity, YASB autostart, Files dual-pane default.
4. Click **✦ Installieren** (Install). Confirm the **UAC** prompt for the Windhawk phase and wait ~2 minutes while the styler mods are compiled locally.
5. Done! First-time tip: click **“Setup location”** on the YASB bar to choose your city for the weather widget.

### CLI (scriptable / unattended)

```powershell
python installer.py --list
python installer.py --cli --theme 08 --components all --yes
python installer.py --cli --theme 01 --components accent,yasb,files,sortier,cursors --accent "#4fa3ff" --accent2 "#ff9fc4" --blur 20 --tint-alpha 0.85 --yes
python installer.py --cli --theme 06 --components windhawk,accent --yes
python installer.py --restore
```

| Option | Description |
|---|---|
| `--theme 01…12` or key (`vaporwave_sapphire`) | Theme preset |
| `--components all,none,accent,windhawk,yasb,files,sortier,cursors,steelar` | Components to install |
| `--accent #rrggbb`, `--accent2 #rrggbb` | Override preset colours |
| `--blur 12…28`, `--tint-alpha 0.50…1.00` | Adjust glass blur / tint opacity for Windhawk |
| `--no-yasb-autostart`, `--dual-pane` | Toggles |
| `--restore` | Restore backups (registry, Files, YASB, cursors) and remove Windhawk styler mods |

---

## 🧩 How it works

```
installer.py                 Tkinter GUI + CLI
abyss_overhaul/
  themes.py                  12 presets + palette helpers (accent, glass, Files, YASB, cursors)
  registry.py                HKCU accent/palette, dark/light mode, backup/restore
  windhawk.py                Windhawk payload + elevated compile/install phase
  yasb.py                    YASB install, stylesheet generation, autostart
  files_app.py               Files install + user_settings.json patching
  sortier.py                 Sortier-Tools + shell context menu + shortcut
  cursors.py                 cursor sets (.cur) install/apply/restore
  fonts.py                   Steelar per-user font install
  assets/
    yasb/config.yaml         bar layout & widgets
    yasb/styles.css.tmpl     stylesheet template ($accent, $bar_bg1, …)
    scripts/elevated_windhawk.ps1   admin phase (run via UAC)
    sortier/Sortier-Tools.ps1       sorting helper (GUI + CLI mode)
    cursors/<theme>/*.cur    180 generated cursor files (12 × 15)
scripts/
  make_cursors.py            rebuild all cursor sets from the theme presets (Pillow)
  render_previews.py         render docs/screenshots/theme-XX.png from docs/gallery.html (headless browser)
```

**Windhawk phase (UAC):** the elevated PowerShell script installs Windhawk via winget if needed, downloads the pinned mod sources (`ramensoftware/windhawk-mods` commit `10366d1`), compiles them with Windhawk's bundled clang, copies the DLLs to `C:\ProgramData\Windhawk\Engine\Mods\64`, writes the mod configuration (theme, tint constants, Start-menu gradient, window-border colours) to `HKLM\SOFTWARE\Windhawk\Engine\Mods\<id>\Settings`, restarts the Windhawk service and Explorer. No third-party binaries are bundled – everything is compiled locally from official sources.

**Backups:** first run saves the original values in `%LOCALAPPDATA%\AbyssDesktopOverhaul\backup\` (`registry.json`, `cursors.json`, `files\user_settings.backup.json`, `yasb\`).

### Rollback

- **Everything at once:** `python installer.py --restore` (or the button in the GUI). It restores accent/theme, Files settings, YASB config and cursors, removes the Sortier-Tools context menu and (UAC) the Windhawk styler mods.
- **Programs stay installed** – remove them separately if you want:
  `winget uninstall AmN.yasb`, `winget uninstall FilesCommunity.Files`, `winget uninstall RamenSoftware.Windhawk`
- Desktop shortcuts `Sortier-Tools.lnk` / `Dateien (Files).lnk` can simply be deleted.

---

## 🔧 Customisation

- **Colours / blur / opacity:** sliders & colour pickers in the installer, or edit [`abyss_overhaul/themes.py`](abyss_overhaul/themes.py) and run `python scripts/make_cursors.py` to regenerate cursors.
- **Top bar layout:** edit `abyss_overhaul/assets/yasb/config.yaml` (widgets per section, home menu entries, weather, quick launcher…) and re-run the installer or copy it to `%USERPROFILE%\.config\yasb\config.yaml` – YASB reloads on save.
- **YASB stylesheet:** `abyss_overhaul/assets/yasb/styles.css.tmpl` (variables: `$accent`, `$accent2`, `$bar_bg1..3`, `$font_display`, `$r_widget`, …).
- **Sortier-Tools:** `abyss_overhaul/assets/sortier/Sortier-Tools.ps1` – `param([switch]$SelfTest, [string]$Action, [string]$Folder)`; run with `-SelfTest` for a quick logic check.

---

## 📜 Credits & licenses

- **This project:** MIT (see [LICENSE](LICENSE)).
- **Windhawk** and the mods [Windows 11 Taskbar Styler](https://windhawk.net/mods/windows-11-taskbar-styler), [Start Menu Styler](https://windhawk.net/mods/windows-11-start-menu-styler), [File Explorer Styler](https://windhawk.net/mods/windows-11-file-explorer-styler), [Notification Center Styler](https://windhawk.net/mods/windows-11-notification-center-styler), [Settings Styler](https://windhawk.net/mods/windows-11-settings-styler), [Window Border Customizer](https://windhawk.net/mods/window-border-customizer) by **m417z** and contributors – fetched at install time from [ramensoftware/windhawk-mods](https://github.com/ramensoftware/windhawk-mods); each mod keeps its own license.
- **YASB** by **amnweb** (MIT) – [github.com/amnweb/yasb](https://github.com/amnweb/yasb). Bar layout inspired by the YASB community themes (config/CSS structure).
- **Files** by the Files Community (MPL-2.0) – [files.community](https://files.community).
- **Steelar** font by **Maknastudio** – free for personal use only ([1001fonts](https://www.1001fonts.com/steelar-font.html)). The installer downloads it from the official page; it is not bundled.
- **Segoe Fluent Icons / Segoe UI Variable / Yu Gothic UI** are part of Windows.

> **Disclaimer:** community project, not affiliated with Microsoft, Windhawk, YASB, Files or Maknastudio. Modifying the shell uses third-party tools (Windhawk mods) – use at your own risk and create a restore point before first use. Windows updates may change theming behaviour; re-run the installer after major updates.

**Deutsch:** [README.de.md](README.de.md)
