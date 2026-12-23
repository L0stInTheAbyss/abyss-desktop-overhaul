# Changelog

## 1.3.0 - 2026-12-24

- **Windows Terminal:** Fastfetch banner (Windows ASCII logo in pink/cyan + system info) in new Windows Terminal PowerShell tabs
- **YASB top bar:** native Audio Visualizer widget (WASAPI loopback bars between media controls and clock)
- **Explorer QoL (Windhawk, 3 new mods → 15 total):**
  - Explorer Tabs Session Saver Revamped (restore Explorer tabs after reopening)
  - Explorer List Zebra Stripes (subtle theme-accent striped rows in Details/List)
  - Better file sizes in Explorer details (MB/GB for big files, scoped to explorer.exe)
- **Wallpaper Engine:** new animated Web wallpaper "Vaporwave Sapphire" (`assets/wallpaper_engine/`),
  copied to `projects/myprojects/VaporwaveSapphire` by the new `wallpaper` component
- **Files integration:** "In Files öffnen" context-menu entry for folders & folder backgrounds
- **System cleanup:** Start recommendations / tips off, Explorer recent & frequent off, Explorer opens This PC
- Lock screen clock styler stays part of the Windhawk payload; docs updated

## 1.2.1 - 2026-12-24

- **Fix: random "budum" sounds.** The sound scheme now only uses WindowsLogon, WindowsUnlock, Minimize
  and Maximize; Open/Close, notification, system-beep (SystemAsterisk/SystemExclamation) and device
  events are back to Windows defaults (they fired in the background without any user action)
- **New Windhawk mod: OverhauldedWin Alt+Tab** – frosted indigo card switcher with cinematic animation
  (Windhawk payload now covers 12 mods)
- Docs updated

## 1.2.0 - 2026-12-24

- **New optional components** (all toggleable in GUI & CLI):
  - `terminal` – Windows Terminal color scheme + acrylic + tab theme + Oh My Posh powerline prompt
  - `lockscreen` – synthwave lock screen image (CSP) + Lock Screen Clock Styler (cyberpunk HUD, violet)
  - `sounds` – synthesized Vaporwave sound scheme (logon, unlock, notifications, minimize/maximize, info/alert, devices)
  - `spotify` – Spicetify theme "VaporwaveSapphire" (color.ini + user.css)
  - `discord` – Vencord theme (indigo glass, pink/cyan accents) enabled in Vencord settings
- Windhawk payload now includes **11 official mods** (added Lock Screen Clock Styler)
- New asset: `abyss_overhaul/assets/lockscreen/vaporwave-sapphire.png`

## 1.1.3 - 2026-12-24

- **Task Manager:** Translucent Task Manager (acrylic backdrop on all pages, XAML row font, opacity 32 %)
  + Task Manager Tab Slide Animation (slide, 280 ms)
- **Brave tabs:** Brave Acrylic (transparent tab strip, toolbar, address bar; blurred menus, popups &
  suggestions; web pages stay opaque) + Translucent Windows scoped to `brave.exe` only (indigo blur,
  no injection into other processes). Restart Brave once after installing.
- Windhawk payload now covers 10 mods; English trailer slides and YouTube metadata updated (v1.1.3)

## 1.1.2 - 2026-12-23

- Promo trailer rebuilt in **English** (1:21 min, new thumbnail); `docs/youtube.md` and
  `scripts/upload_youtube.py` now use English title/description/tags/chapters
- Release assets refreshed (ZIP + English trailer + thumbnail)
- Windhawk: `xamlDiagnosticsHandling` preset to `block` for the Taskbar and File Explorer stylers –
  prevents the XAML diagnostics prompt/conflict with TranslucentTB, ExplorerBlurMica & similar tools

## 1.1.1 - 2026-12-23

- Privacy cleanup: removed the real desktop/Start/Explorer screenshots and the trailer built from them;
  replaced the hero image with the sanitized theme mockup
- Mockups, gallery and trailer no longer contain a personal username; local paths replaced by
  `%LOCALAPPDATA%` / dynamic placeholders (`__SORTIER_SCRIPT__` in the YASB config)
- Upload helper now uses `%USERPROFILE%\Documents\YouTube\client_secret.json` by default
- Repository history reset (fresh initial commit) so removed screenshots are not recoverable from git

## 1.1.0 - 2026-12-23

- Renamed the project to **Abyss's Desktop Overhaul** (GitHub repo `abyss-desktop-overhaul`,
  Python package `abyss_overhaul`, data folder `%LOCALAPPDATA%\AbyssDesktopOverhaul`)
- Start menu: diagonal glass → accent2 → accent gradient + theme corner radius (Start Menu Styler `controlStyles`)
- Windows: 6th Windhawk mod **Window Border Customizer** – clean, thin, rounded theme-coloured borders
  (normal, maximized, unfocused, context menus & tooltips)
- Installer: Windhawk phase now compiles 6 mods (header-injected mod id fixes PowerShell arg quoting);
  existing runtime libs are skipped safely
- Added 1:36 min promo trailer (`docs/promo/abyss-desktop-overhaul-trailer.mp4`, built by
  `scripts/make_video.py`), YouTube metadata/chapters (`docs/youtube.md`) and channel link

## 1.0.0 - 2026-12-23

First public release.

- **Installer (GUI + CLI)** with 12 anime theme presets and selectable components:
  `accent`, `windhawk`, `yasb`, `files`, `sortier`, `cursors`, `steelar`
- **12 themes:** Sakura Glass, Celestial Navy, Manga Pop, Lofi Blue Hour, Kawaii Pastel,
  Neon Tokyo Techwear, Ghibli Sky, Vaporwave Sapphire, Frosted Crystal, Sumi-e Midnight,
  Starlight Idol, Aqua Current
- **Windows accent palette** + dark/light mode + transparency per theme, full backup/restore
- **Windhawk phase (elevated):** installs Windhawk via winget, compiles 6 pinned official mods
  with Windhawk's own clang (Taskbar Styler, Start Menu Styler, File Explorer Styler,
  Notification Center Styler, Settings Styler, Window Border Customizer), writes settings
  (glass tint / blur / saturation, Start menu diagonal gradient, clean theme-coloured window borders)
- **YASB top bar** with generated stylesheet per theme (home menu, quick launch, active window,
  weather, media, clock/calendar, CPU/RAM/Disk/Traffic, volume, systray, power menu, autostart)
- **Files (files.community)** configured with theme colours, Details layout, folders first,
  filter bar, sorting toolbar and Alt+1…0 sorting shortcuts
- **Sortier-Tools** PowerShell helper (sort by type/date, top 25 files, duplicate finder,
  empty folders, undo) + desktop shortcut + classic shell context menu (also in Files)
- **12 cursor sets** (15 `.cur` files each) generated from the theme colours
- **Steelar** display font per-user install (downloaded from 1001fonts)
- README (EN/DE), live gallery, 12 rendered preview screenshots, real desktop screenshots,
  MIT license, release workflow
