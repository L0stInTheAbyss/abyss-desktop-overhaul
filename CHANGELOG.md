# Changelog

## 1.15.2 - 2026-12-25

- **Cleaner Raycast search flyout**: Search page height reduced from 680 to 540 px
  (`Cortana.UI.Views.TaskbarSearchPage` + RootGrid + OuterBorderGrid, `Height/MinHeight/MaxHeight=540`)
  and result titles set to 15 px - less empty space below the results; start menu panel stays 840x680 at
  `PaletteOffsetY=-120`; `windhawk.py` updated with the compact-search controlStyles

## 1.15.1 - 2026-12-24

- **Raycast Start menu moved lower**: `PaletteOffsetY=-120` (sits near the taskbar instead of the middle of the screen)
- **Search view fixed**: `SearchOffsetY=0`, `SearchWidth=840` - typing in the Start menu now opens the Raycast-styled
  Windows Search flyout properly with visible search bar and local results (no clipped top, no huge empty panel);
  `windhawk.py` startmenu constants updated to match

## 1.15.0 - 2026-12-24

- **Start menu search restored**: the Raycast Start menu keeps its search bar again (the earlier hidden-search
  controlStyle was removed); panel stays 840x680 and centred (`PaletteOffsetY=-390`)
- **Windows Search de-Binged**: `scripts/disable_search_web.py` disables Bing/web search, cloud search content and
  search box suggestions via HKCU policies (`DisableSearchBoxSuggestions`, `DisableWebSearch`,
  `ConnectedSearchUseWeb=0`, `BingSearchEnabled=0`, `IsMSACloudSearchEnabled=0`, `IsAADCloudSearchEnabled=0`,
  `IsDynamicSearchBoxEnabled=0`, ...) - the Win search flyout now only shows local apps/settings/files instead of the
  big Bing web-suggestion page; previous values backed up in `backup\search_web.json`
- Steam quick.css v1.14 fixes included: sidebar category headers, separator band under main nav, activity textarea

## 1.14.0 - 2026-12-24

- **Files instead of Explorer everywhere**: `scripts/set_files_default.py` sets per-user shell verbs for
  folders (`Folder`), directories (`Directory`), drives (`Drive`) and "Dieser PC" (CLSID ...\shell) to open
  `files-stable.exe` (with `shell:MyComputerFolder` for This PC); previous values backed up in
  `backup\files_default.json`. Tested: opening folders, drives and This PC now opens Files.
- **Raycast Start menu tuned**: panel enlarged to 840x680 and moved to screen centre (`PaletteOffsetY=-390`),
  the Windows-style search box is hidden (`StartMenu.SearchBoxToggleButton#SearchBoxToggleButton` collapsed) -
  pure app-launcher panel; `windhawk.py` updated accordingly
- **Steam quick.css**: sidebar category header rows (`MSDmMwRUhl8-`, e.g. FAVORITEN/HORROR/OHNE KATEGORIE) now
  navy-blue gradient instead of grey; grey separator band under the main nav (`_1vRnipgcEJM-`) themed;
  activity/comment textarea (`_3hcvNUmPUSU-`) with navy glass background, ice border and themed placeholder;
  all merged into `assets/steam/quick.css`

## 1.13.0 - 2026-12-24

Less Windows 11, more custom look + remaining Steam surfaces themed:

- **Taskbar**: Windhawk Taskbar Styler now uses the **DockLike** theme with a custom dark-glass tint built from
  the active theme glass colour (floating centred dock + separate rounded tray pill instead of the full-width
  Windows 11 bar); installer payload (`windhawk.py`) builds `DockBackground` from the theme
- **Start menu**: Windhawk Start Menu Styler now uses the **Raycast** theme - compact 720x500 command-palette
  style glass panel with search bar and app grid, tinted in theme colours via styleConstants (glass tint,
  accent border/hover/selection, text colours); no longer the standard Windows 11 Start layout
- **Steam library leftovers**: themed the sidebar "Startseite" strip (`OMX-rn-oGME-`), the "Spiele und Software"
  category dropdown (`RcfQhG7l5pc-`), the library bottom bar ("Spiel hinzufügen", "Downloads verwalten",
  "Freunde & Chat" - `_--1xTZwIX4E-`), the "Hochscrollen" button (`e8-rf3Iuvpw-`) and white default text/scrollbars
- **Steam Friends window**: full theme for the separate Freundesliste window (header gradient, tabs, friends list
  background, section titles, footer, friend rows + hover, text colours, scrollbar)
- **Steam game/app details page**: removed grey default page background, themed hero gradient, "SPIELEN/INSTALLIEREN"
  button in glacier-blue gradient with dark text, sub-navigation tab row, news/featured cards, right-column panels
  (Notizen, Sammelkarten, DLC ...), plugin boxes (HLTB info)
- `assets/steam/quick.css` now includes all of the above (Steam Millennium Quick CSS)

## 1.12.1 - 2026-12-24

- **Removed the 6 game-specific profile plugins** (FaceIt Stats, Leetify Extension, CSStats.gg Extension,
  CS2 Profile Stats, CSWatch Plugin, Dota 2 Stats) - they were all CS / Dota-only, no general profile stats
- **Added Sortium 2.2.1** (`3ea0f87035a7`): advanced library sorting based on global completion metrics
- General stats keep covered by the already installed Achievement Groups (SteamHunters), HLTB, Player Count and Sortium;
  10 Millennium plugins remain enabled

## 1.12.0 - 2026-12-24

- **New accent tone = the YASB "WINTER" pill blue `#8dbfe8`** (secondary `#b6d5f1`), dark surfaces unchanged
  (night navy `#081725` / `#0B1D2E`, still no light mode):
  - Windows accent, YASB bar stylesheet, Files, Terminal and new cursor files (`lonely_winter`) regenerated
  - Windhawk all 15 mods recompiled with the new accent (Start menu gradient, window borders, notifications, Alt-Tab)
  - Steam skin (`assets/steam/quick.css`): accent -> `#8dbfe8`, frost highlights -> `#b6d5f1`
  - 10 icons, screensaver, Rainmeter Mond controls, lock screen `lonely-winter.png`, Vencord `lonely-winter.theme.css`
    and VS Code / Cursor theme "Abyss Lonely Winter" retinted to the same tone
- **Brave untouched**: horizontal tabs stay in dark mode (no light theme, no vertical tabs)

## 1.11.0 - 2026-12-24

**A Lonely Winter** showcase (ice-blue snowy mountains + white snow tree wallpaper, dark mode only) + profile statistics plugins:

- Custom dark theme palette **A Lonely Winter**: night navy `#081725` / `#0B1D2E` surfaces, glacier blue `#7fb8e6` accent,
  frost white `#cfe6fb` secondary, ice-white text `#eaf4ff`, Steelar display font - applied via Theme Switcher to
  Windows accent, YASB bar, Files, Terminal and Windhawk (all 15 mods recompiled with cold navy tint)
- New cursor set `assets/cursors/lonely_winter/` (15 `.cur` files) generated with `scripts/make_cursors.py`
- **Steam skin** (`assets/steam/quick.css`) recoloured: deep night-navy library, glacier-blue accents, frost-white
  highlights, upgraded polish layer (rounded glow covers, pill inputs, gradient buttons, translucent panes)
- **10 icons** recoloured to night navy / glacier blue / snow white; **screensaver** recoloured (snow moon, icy ridges,
  falling snow, white clock "A LONELY WINTER"); **lock screen** `lonely-winter.png`; **Vencord** theme
  `lonely-winter.theme.css`; **VS Code / Cursor** theme "Abyss Lonely Winter"; Rainmeter Mond frost-blue controls
- YASB logo reads **WINTER** / tooltip **A LONELY WINTER**
- **6 profile statistics plugins** installed & enabled (FaceIt Stats, Leetify Extension, CSStats.gg Extension,
  CS2 Profile Stats, CSWatch Plugin, Dota 2 Stats) - 15 Millennium plugins in total; avatar / profile artwork untouched
- The showcase wallpaper is Wallpaper Engine workshop item "A Lonely Winter" (1851524277, artwork by Binu Balan);
  it is not bundled in this repo. The generated Misty Pines web wallpaper remains available as an asset.

## 1.10.0 - 2026-12-24

- **9 Millennium plugins installed and enabled** (pinned commits from the official steambrew.app registry):
  Easy SteamGrid 4.6.3, HLTB for Steam 2.3.0, Steam Librarian 3.0.2, Player Count 1.0.0, Achievement Groups 2.1.1,
  Collections+ 3.1.3, Easy Restart / Reload for Steam 1.6.0, Recent Chats 0.4.1, Fullscreen Notifications Fix 1.0.1
- Plugin docs: `docs/steam-plugins.md` (incl. IDs for star-format plugins Size on Disk, Taskbar Download progress,
  Launch Options Shortcut that must be installed through the Millennium UI)
- Profile artwork (avatar, avatar frame, profile background/showcases) intentionally untouched

## 1.9.0 - 2026-12-24

Steam polish round (Misty Pines):

- **Library polish layer** in `assets/steam/quick.css`: translucent glass main pane / sidebar / top bar so the misty
  backdrop glows through, rounded game covers with hover-lift and cyan glow, rounded news cards, glowing cyan active
  nav entry, brightened glass-hover top menu items, glass hover for sidebar game rows and home/collections links,
  pill-shaped inputs with focus glow, navy dropdowns, azure-to-cyan gradient primary buttons + navy secondary buttons,
  blue-to-cyan gradient scrollbars
- **Misty Pines Steam startup movie** (`assets/steam/misty_pines_startup.webm`): 6.8 s VP9 720p, rendered by
  `scripts/make_startup_movie.py` (PIL frames + ffmpeg): drifting fog, glowing snow motes and an animated Steelar
  "MISTY PINES" title; installed to `Steam\steamui\movies\misty_pines_startup.webm`

## 1.8.0 - 2026-12-24

**Misty Pines** conversion (reference: blue foggy pine forest, glowing snow motes, white Steelar clock):

- Core look switched to preset **06 Neon Tokyo Techwear** palette (electric azure `#22a7ff`, glacial cyan `#7cf3ff`,
  pine-navy glass, Steelar display font) through `switcher.pyw --theme 06` - accent, YASB bar, Files, Terminal,
  cursors and Windhawk (all 15 mods recompiled, light-cold tint, new Start gradient/borders/Alt+Tab).
- **New animated Wallpaper Engine wallpaper "Misty Pines"** (`assets/wallpaper_engine/misty_pines/`,
  installed to `myprojects/Abyss_MistyPines`): procedural foggy blue spruce forest, cyan haze, light rays,
  drifting mist banks and 150 glowing snow/light motes; `scripts/make_misty_pines.py` renders the preview,
  the `misty-pines.png` lock screen and installs/opens the project.
- **Rainmeter Mond**: white Steelar clock centred over the forest, cyan media controls, shifted layout.
- **Screensaver** recoloured: deep-blue night sky, pale moon, dark pine ridges, cyan-blue grid, snow motes, white clock.
- **Icon pack** recoloured to pine navy / azure / glacial cyan (10 icons regenerated).
- **Steam skin** (`assets/steam/quick.css`): pine-navy library, azure accents, glacial-cyan highlights,
  azure-to-cyan gradient scrollbars.
- **Vencord** theme generated for preset 06 (`neon-tokyo-techwear.theme.css`; `discord()` now disables all
  previously generated Abyss themes cleanly); **lock screen** uses `misty-pines.png`.
- **VS Code / Cursor theme "Abyss Misty Pines"** (`extras/vscode/abyss-misty-pines/`).
- YASB logo reads **PINES** / tooltip **MISTY PINES**; docs showcase updated.

## 1.7.0 - 2026-12-24

Full **Sakura Glass (01)** conversion of the showcase machine and repo assets:

- **Wallpaper Engine web wallpapers fixed + pastel palette**: fixed a JS colour-template bug that stopped the
  sun/grid/petals from rendering in all 12 generated wallpapers; light themes now get a pastel daylight palette
  (blue -> blush -> pink sky, pink sun, lilac ridges, blush grid, subtle vignette). Regenerated all 12 variants.
- **Sakura screensaver** (`assets/screensaver/AbyssVaporwave.cs`): pastel sky, pink sun, blue/lilac mountains,
  dark-indigo clock, pink-blue grid, sakura petals; guards against accidental instant close by synthetic mouse moves.
- **Sakura icon pack**: `scripts/make_icons.py` now uses sakura pink / sky blue / plum, regenerated all 10 icons.
- **Theme-aware Vencord + lock screen**: `discord()` picks a blush-white glass palette with dark ink text and writes
  `<theme>.theme.css` (old vaporwave theme disabled); `lockscreen()` selects `sakura-glass.png` for theme 01.
- **Steam skin** (`assets/steam/quick.css`): dusk-plum library, sakura pink accents, sky-blue highlights,
  pink-to-blue gradient scrollbars.
- **Core theme switch** via `switcher.pyw --theme 01`: accent, YASB bar, Files, Terminal, cursors, Wallpaper Engine.
- Rainmeter Mond recoloured (dark-indigo text, pink buttons), YASB logo now reads SAKURA / SAKURA GLASS.
- **VS Code / Cursor theme "Abyss Sakura"** added (`extras/vscode/abyss-sakura/`, light blush glass UI).
- Auto-Theme scheduled tasks removed so the desktop stays Sakura (Theme Switcher shortcut still switches manually).
- Docs: README EN/DE showcase now Sakura Glass.

## 1.6.1 - 2026-12-24

- **Removed the custom sound scheme** (`sounds` component): Windows default sounds restored
  (Windows Logon, Windows Unlock; Minimize/Maximize silent as before), generated WAV folder deleted,
  `sounds` dropped from installer/README/docs

## 1.6.0 - 2026-12-24

- **Steam Millennium v3.8.0** (open-source Steam modding framework) installed into the Steam folder
  (`wsock32.dll` + `millennium/`, verified SHA-256 of the release ZIP; reversible by deleting both)
- **Abyss Vaporwave Steam skin**: `assets/steam/quick.css` - Millennium Quick CSS restyling the current Steam
  client (top bar, library sidebar, library home, content panes) in indigo with pink accent, cyan highlights,
  neon gradient scrollbars and glossy radial backdrop; device-token palette overrides included
- **Steam library artwork for 100 apps** via `scripts/steam_grid_covers.py`: downloads official Steam CDN
  portrait capsules (`<appid>p.jpg`), heroes (`_hero.jpg`), logos (`_logo.png`) and wide capsules (`<appid>.jpg`)
  into `userdata/<id>/config/grid` - the same SteamGridDB-compatible layout; 375 artwork files (39.7 MB)
  (SteamGridDB's own API requires a personal API key, so official Steam artwork is used)

## 1.5.0 - 2026-12-24

- **Rainmeter "Mond"** skin pack (Clock, Weather, Player, Recycle Bin) configured in Vaporwave colours (pink buttons, Berlin weather, 24 h clock)
- **Auto-Theme by time of day**: `scripts/auto_theme.py` registers two daily Windows scheduled tasks -
  08:00 light theme `Sakura Glass (01)`, 20:00 `Vaporwave Sapphire (08)`; `--uninstall` removes them
- **Expanded neon icon pack**: `scripts/make_icons.py` now generates and registers 10 per-user icons
  (This PC, Recycle Bin empty/full, Documents, Downloads, Music, Pictures, Videos, Network, Control Panel)
- **VS Code / Cursor theme** "Abyss Vaporwave" (`extras/vscode/abyss-vaporwave/`): dark indigo UI, pink keywords,
  cyan functions, mint strings, full terminal ANSI palette
- Companion apps (installed alongside, not part of the repo build): Twinkle Tray (monitor brightness),
  EarTrumpet (per-app volume mixer, autostart shortcut), ModernFlyouts, Microsoft PowerToys
- Not included in this round: audio-reactive wallpaper, theme hotkey, boot logo, Steam Millennium/SteamGridDB,
  Windhawk Acrylic Color Glows, Nilesoft Shell, Start menu background/account picture, second YASB dock

## 1.4.0 - 2026-12-24

- **Abyss Theme Switcher** (`switcher.pyw`, desktop shortcut, GUI + CLI): switches the whole desktop live
  between the 12 themes - accent colour/palette, YASB bar stylesheet, Files colours, Terminal scheme,
  cursor set and Wallpaper Engine wallpaper
- **12 animated Wallpaper Engine web wallpapers** (one per theme palette, `assets/wallpaper_engine/<key>/`),
  generated by `scripts/make_wallpapers.py`; the `wallpaper` component installs all of them
- **Vaporwave Screensaver** (`AbyssVaporwave.scr`, C# WinForms): sun, animated neon grid, stars, petals,
  big Steelar clock + date; 10 min idle, Esc/mouse exits; compiled locally by the `screensaver` component
- **New components:** `switcher`, `screensaver`; `wallpaper` now installs all 12 variants
- System cleanup also enables seconds in the taskbar clock
- Companion apps installed alongside (not part of the repo build): ModernFlyouts (modern volume/brightness OSDs),
  Microsoft PowerToys (FancyZones, PowerToys Run); custom per-user desktop icons (This PC, Recycle Bin)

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
