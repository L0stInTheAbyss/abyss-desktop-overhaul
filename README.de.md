# ✦ Abyss's Desktop Overhaul

[![Release](https://img.shields.io/github/v/release/L0stInTheAbyss/abyss-desktop-overhaul?style=for-the-badge&logo=github&color=22a7ff)](https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/latest)
[![Windows 11](https://img.shields.io/badge/Windows-11-7cf3ff?style=for-the-badge&logo=windows11&logoColor=white)](#voraussetzungen)
[![License MIT](https://img.shields.io/badge/License-MIT-9b8cff?style=for-the-badge)](LICENSE)

**Ein Installer. 12 Anime-Themes. Du entscheidest, was installiert wird.**

Komplettes, umkehrbares Windows-11-Overhaul: gläserne Taskbar & Startmenü, **YASB-Top-Bar**,
**Files** als Datei-Manager mit Sortier-Superkräften, **Sortier-Tools**, Neon-Cursor, saubere
gerundete **Fenster-Ränder** in der Theme-Farbe und passende Windows-Akzentpalette. Es wird
**nichts in `C:\Windows` gepatcht** – alles liegt in `HKCU`, Windhawk und Per-User-Apps.

![Neon Tokyo Techwear – UI-Mockup](docs/screenshots/theme-06.png)

> UI-Mockup des Presets **06 Neon Tokyo Techwear** (dunkel, Steelar-Schrift). Der aktuelle Showcase-Look **A Lonely Winter** (v1.11.0) verfeinert das zu einer kalten Nachtblau-/Gletscherblau-/Schneeweiß-Palette passend zum eisigen Berg-Wallpaper mit weißem Schneebaum - nur Dunkelmodus, kein Hellmodus.

## 🎬 Video

[![Trailer ansehen](https://img.shields.io/badge/▶%20Trailer%20ansehen-MP4%201%3A21-ff5bd0?style=for-the-badge&logo=github)](https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/download/v1.15.0/abyss-desktop-overhaul-trailer.mp4)

1:21-min-Trailer auf **Englisch** (1920×1080, alle 12 Theme-Vorschaukarten + Feature-Slides, synthetischer Synthwave-Loop):
[`docs/promo/abyss-desktop-overhaul-trailer.mp4`](docs/promo/abyss-desktop-overhaul-trailer.mp4) ·
YouTube-Titel, Beschreibung, Tags & Kapitel zum Kopieren: [`docs/youtube.md`](docs/youtube.md)

## 🎨 Die 12 Themes

| # | Theme | Stimmung |
|---|-------|----------|
| 01 | **Sakura Glass** | Hell · Himmelblau + Sakura-Pink · Milchglas |
| 02 | **Celestial Navy** | Dunkel · Mitternachts-Navy + Cyan-Sterne |
| 03 | **Manga Pop** | Hell · Weiß + Royal Blue · Comic-Panels |
| 04 | **Lofi Blue Hour** | Dunkel · Indigo + warmes Bernstein-Licht |
| 05 | **Kawaii Pastel** | Hell · Babyblau + Lavendel, Pillen & Funkeln |
| 06 | **Neon Tokyo Techwear** | Dunkel · Schiefer + Azur-HUD |
| 07 | **Ghibli Sky** | Hell · Aquarellwolken & Himmel |
| 08 | **Vaporwave Sapphire** | Dunkel · Saphir + Pink/Cyan-Neon |
| 09 | **Frosted Crystal** | Hell · Eisweiß + Gletscherblau |
| 10 | **Sumi-e Midnight** | Dunkel · Tusche-Navy, Goldlinien, minimalistisch |
| 11 | **Starlight Idol** | Dunkel · Royalblau + Champagner-Gold |
| 12 | **Aqua Current** | Dunkel · Teal/Azur-Wellen, frisch & sportlich |

Alle 12 Vorschaukarten: [`docs/screenshots/theme-01.png` … `theme-12.png`](docs/screenshots) ·
interaktive Galerie: [`docs/gallery.html`](docs/gallery.html).

## ✨ Komponenten

| Komponente | Wirkung |
|---|---|
| **accent** | Windows-Akzentfarbe + 8-stufige Palette, Dunkel/Hell, Transparenz, DWM-Kolorierung |
| **windhawk** | Windhawk + **15 offizielle Mods** (lokal aus gepinnten Quellen kompiliert): Taskbar-, Startmenü-, Explorer-, Benachrichtigungs- & Settings-Styler (Glas-Tint), **Startmenü** mit diagonalem Glas→Akzent2→Akzent-Verlauf, **Window Border Customizer** (saubere, dünne, gerundete Fenster-Ränder in Theme-Farbe – auch maximiert, dezent unfokussiert, für Menüs & Tooltips), **Translucent Task Manager** (Acryl-Task-Manager auf allen Seiten, XAML-Zeilenfont), **Task Manager Tab Slide Animation**, **Brave Acrylic** + **Translucent Windows** (nur für `brave.exe`: gläserne Tab-Leiste, Toolbar & Adressleiste, unscharfe Menüs; Webseiten bleiben deckend), **Lock Screen Clock Styler** (Cyberpunk-HUD-Uhr auf dem Sperrbildschirm), **OverhauldedWin Alt+Tab** (frosted Indigo-Karten-Switcher mit Kino-Animation), **Explorer Tabs Session Saver Revamped** (Explorer-Tabs wiederherstellen), **Explorer List Zebra Stripes** (dezent gestreifte Zeilen in Akzentfarbe) und **Better file sizes in Explorer details** (MB/GB, auf explorer.exe begrenzt). |
| **yasb** | YASB-Top-Bar mit generiertem Stylesheet: Logo/Home-Menü, Schnellsuche (`Alt+Space`), aktives Fenster, Wetter, Medien, nativer Audio-Visualizer, Uhr/Kalender, CPU, RAM, Disk, Traffic, Lautstärke, Systray, Power-Menü, Autostart |
| **files** | Files: Acrylic, Theme-Flächenfarben, Details-Ansicht, Ordner zuerst, Filterleiste, Sortier-Toolbar, **Alt+1…0 Shortcuts** (Name/Datum/Größe/Typ/Richtung/Ordner zuerst/Dateien zuerst/gemischt/Dual-Pane/Filter); **„In Files öffnen“**-Kontextmenü für Ordner; System-Cleanup (Start-Empfehlungen, Explorer-Verlauf) |
| **sortier** | Sortier-Tools: nach Dateityp/Datum sortieren, Top-25-Dateien, Duplikate (MD5 → `_Duplikate`), leere Ordner entfernen, Undo – mit Vorschau & Bestätigung. Desktop-Verknüpfung + Kontextmenü (auch in **Files → Weitere Optionen**) |
| **cursors** | 15 eigene Cursor pro Theme (Pfeil, Hand, IBeam, Warten, Fadenkreuz, Größenpfeile, Stift …) in Akzent/Sekundärfarben |
| **steelar** | Steelar-Schrift (frei für private Nutzung, 1001fonts) für Logo & Uhr |
| **terminal** | Windows Terminal: Theme-Farbschema, Acryl + Mica-Tabs, Oh-My-Posh-Powerline-Prompt und ein Fastfetch-Banner (Windows-Logo in Pink/Cyan + Systeminfos) in neuen Tabs |
| **lockscreen** | Synthwave-Sperrbildschirmbild (`Pictures\Lockscreen`) + HUD-Uhr auf dem Sperrbildschirm |
| **spotify** | [Spicetify](https://spicetify.app)-Theme `VaporwaveSapphire` für Spotify (Farben + CSS) |
| **discord** | Vencord-Theme (Indigo-Glas, Pink/Cyan-Akzente) in `%APPDATA%\Vencord\themes`, automatisch aktiviert |
| **wallpaper** | **12 animierte Wallpaper-Engine-Web-Wallpapers** – eine Variante pro Theme-Palette (Sonne, bewegtes Neon-Grid, Sterne, Sakura) in `projects\myprojects\Abyss_XX_*` |
| **switcher** | **Abyss Theme Switcher** als Desktop-Verknüpfung (GUI + CLI): alle 12 Themes live wechseln – Akzent, YASB-Bar, Files, Terminal, Cursor & Wallpaper-Engine-Wallpaper |
| **screensaver** | **Misty-Pines-Screensaver** (`AbyssVaporwave.scr`): tiefblauer Dunst-Nachthimmel, blasser Mond, dunkle Tannenkämme, leuchtende Schneepartikel, große Steelar-Uhr + Datum; 10 Min Inaktivität |

### Bonus-Setup (Showcase-Rechner – aktueller Look: A Lonely Winter)
- **Rainmeter „Mond“**-Widgets (Uhr, Wetter, Player, Papierkorb) im A-Lonely-Winter-Look: weiße Steelar-Uhr zentriert über der Schneeszene, frostblaue Mediensteuerung
- **10-teiliges A-Lonely-Winter-Icon-Pack**: `scripts/make_icons.py` (Dieser PC, Papierkorb, Dokumente, Downloads, Musik, Bilder, Videos, Netzwerk, Systemsteuerung; pro Benutzer, mit Backup)
- **VS Code-/Cursor-Themes**: „Abyss Lonely Winter“ (Nachtblau / Gletscherblau, aktueller Look) in `extras/vscode/abyss-lonely-winter/`, dazu „Abyss Misty Pines“, „Abyss Sakura“ und „Abyss Vaporwave“
- **Begleit-Apps**: Twinkle Tray (Monitor-Helligkeit), EarTrumpet (Lautstärke pro App), ModernFlyouts (moderne OSDs), Microsoft PowerToys
- **Steam Millennium v3.8.0 + Abyss-A-Lonely-Winter-Skin (aufpoliert)**: `assets/steam/quick.css` - tiefe Nachtblau-Bibliothek, Gletscherblau-Akzente, Frostweiß-Highlights, halbtransparente Glasflächen, abgerundete Cover mit Hover-Lift + Frost-Glow, leuchtender aktiver Nav-Eintrag, Pill-Suchfelder, Navy-Dropdowns, Gletscherblau-zu-Frost-Gradient-Buttons, Glas-Hover für Seitenleisten-Zeilen/Menüpunkte, Gradient-Scrollbars
- **Misty-Pines-Steam-Startvideo**: `assets/steam/misty_pines_startup.webm` (VP9, 1280x720, 6,8 s, 525 KB) gerendert mit `scripts/make_startup_movie.py` - ziehender Nebel, leuchtende Schneepartikel und animierter Steelar-Titel „MISTY PINES“; installiert unter `Steam\steamui\movies\misty_pines_startup.webm`; Installation durch Entpacken des offiziellen `millennium-v3.8.0-windows-x86_64.zip` in den Steam-Ordner und Kopieren von `quick.css` nach `Steam\millennium\config\quick.css`
- **Animiertes Misty-Pines-Wallpaper**: eigenes Wallpaper-Engine-Web-Projekt `assets/wallpaper_engine/misty_pines/` (dunstiger blauer Tannenwald, ziehender Nebel, Lichtstrahlen, leuchtende Schneepartikel) installiert nach `myprojects\Abyss_MistyPines`; `scripts/make_misty_pines.py` rendert außerdem Preview und das Sperrbild `misty-pines.png`
- **Windows-Suche ohne Bing-Ballast**: `scripts/disable_search_web.py` deaktiviert Web-/Cloud-Vorschläge per HKCU-Policies (Backup: `backup\search_web.json`); das Startmenü (Raycast) behält seine eigene Suchleiste
- **Files als Standard-Dateimanager**: `scripts/set_files_default.py` registriert Shell-Verben pro Benutzer, sodass Ordner, Laufwerke und „Dieser PC“ in Files öffnen (Backup: `backup\files_default.json`)
- **Eigene Windows-Optik**: Taskleiste nutzt das Windhawk-Taskbar-Styler-Theme **DockLike** mit getöntem Glas-Dock; Startmenü nutzt das **Raycast**-Command-Palette-Theme (kompaktes Glas-Panel, Theme-Akzente) - beides wird in `windhawk.py` aus den Theme-Farben erzeugt
- **10 Millennium-Plugins** (Details: [`docs/steam-plugins.md`](docs/steam-plugins.md)): Easy SteamGrid (SGDB-Button), HLTB for Steam, Steam Librarian, Player Count, Achievement Groups (SteamHunters), Collections+, Easy Restart / Reload, Recent Chats, Fullscreen Notifications Fix, Sortium (Bibliotheks-Sortierung nach Completion-Metriken) - keine CS-/Dota-only-Profil-Plugins; Avatar / Profil-Artwork bleibt unangetastet
- **Steam-Bibliotheks-Artworks**: `scripts/steam_grid_covers.py` füllt `userdata\<id>\config\grid` mit offiziellen Steam-CDN-Portraits, Hero-Bildern und Logos für die ganze Bibliothek (SteamGridDB-kompatibles Dateiformat)

**Wallpaper:** wird nie angefasst (Wallpaper Engine / eigenes Bild bleibt).

- **Task-Manager:** transluzenter Acryl-Hintergrund auf allen Seiten (Prozesse, Leistung, App-Verlauf, Autostart, Benutzer, Details, Dienste) + Slide-Animation beim Tab-Wechsel – inkl. Theme-Fensterrand.
- **Brave-Tabs:** Acryl-Hintergrund hinter Tab-Leiste, Toolbar und Adressleiste, unscharfe native Menüs/Popups/Vorschläge; das Fenster behält den Theme-Rand. (In Windhawk → Brave Acrylic *Webpage background* aktivieren, wenn auch Webseiten transparent sein sollen.)

## 🚀 Installation

```powershell
git clone https://github.com/L0stInTheAbyss/abyss-desktop-overhaul.git
cd abyss-desktop-overhaul
python installer.py
```

1. Theme wählen (Farben + Beschreibung werden angezeigt)
2. Komponenten an-/abwählen (Standard: alle)
3. Optional: Akzent-/Sekundärfarbe überschreiben, Blur & Glas-Deckkraft, YASB-Autostart, Files-Dual-Pane
4. **✦ Installieren** → **UAC** für die Windhawk-Phase bestätigen (~2 Min. Kompilieren)
5. Beim ersten Mal auf **„Setup location“** in der YASB-Bar klicken und Stadt wählen (Wetter)

### CLI

```powershell
python installer.py --list
python installer.py --cli --theme 08 --components all --yes
python installer.py --cli --theme 01 --components accent,yasb,files,sortier,cursors --accent "#4fa3ff" --accent2 "#ff9fc4" --blur 20 --tint-alpha 0.85 --yes
python installer.py --restore
```

Komponenten: `accent, windhawk, yasb, files, sortier, cursors, steelar` (oder `all` / `none`).

## 🧩 Funktionsweise & Struktur

- `installer.py` – Tkinter-GUI + CLI
- `abyss_overhaul/themes.py` – 12 Presets + Paletten-/Farb-Helfer
- `abyss_overhaul/registry.py` – Akzent/Palette, Dunkel/Hell, Backup/Restore (HKCU)
- `abyss_overhaul/windhawk.py` + `assets/scripts/elevated_windhawk.ps1` – lädt Windhawk-Modquellen (Commit `10366d1` von `ramensoftware/windhawk-mods`), kompiliert mit Windhawks clang, schreibt Registry & Settings
- `abyss_overhaul/yasb.py` + `assets/yasb/{config.yaml,styles.css.tmpl}` – Bar & Stylesheet
- `abyss_overhaul/files_app.py`, `sortier.py`, `cursors.py`, `fonts.py` – Files-Konfiguration, Sortier-Tools + Kontextmenü, Cursor, Steelar
- `abyss_overhaul/assets/cursors/<theme>/*.cur` – 180 Cursor-Dateien (12 × 15)
- `scripts/make_cursors.py`, `scripts/render_previews.py` – Entwickler-Tools (Pillow)
- Backups: `%LOCALAPPDATA%\AbyssDesktopOverhaul\backup\`

## 🔄 Rollback

- `python installer.py --restore` (oder Button in der GUI): stellt Registry, Files, YASB & Cursor aus dem Backup wieder her, entfernt das Sortier-Tools-Kontextmenü und (per UAC) die Windhawk-Mods.
- Programme bleiben installiert: `winget uninstall AmN.yasb`, `winget uninstall FilesCommunity.Files`, `winget uninstall RamenSoftware.Windhawk`.

## 📜 Credits & Lizenzen

MIT für dieses Projekt ([LICENSE](LICENSE)). **Windhawk** & Mods von **m417z** und Mitwirkenden
(von [ramensoftware/windhawk-mods](https://github.com/ramensoftware/windhawk-mods) zur Installationszeit geladen, eigene Lizenzen).
**YASB** von amnweb (MIT). **Files** von der Files Community (MPL-2.0). **Steelar** von Maknastudio
(nur private Nutzung, wird von 1001fonts geladen, nicht mitgeliefert). Kein offizielles Microsoft-/Windhawk-/YASB-/Files-Projekt – Nutzung auf eigenes Risiko, vorher Wiederherstellungspunkt anlegen. Nach größeren Windows-Updates Installer ggf. erneut ausführen.

**English:** [README.md](README.md)
