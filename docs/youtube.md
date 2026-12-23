# YouTube Upload – Abyss's Desktop Overhaul

**Video:** [`docs/promo/abyss-desktop-overhaul-trailer.mp4`](promo/abyss-desktop-overhaul-trailer.mp4)
(1920×1080, 30 fps, 1:21 min, H.264/AAC, ~3.3 MB, deutsche Textkarten, synthetischer Synthwave-Loop ohne Voice-over)

**Thumbnail:** [`docs/promo/thumbnail.png`](promo/thumbnail.png) (1280×720, Frame der Titelkarte)

## Titel (DE)

```
Abyss's Desktop Overhaul – 12 Anime-Themes für Windows 11 in EINEM Installer (Open Source)
```

**Alternative (EN):**
```
Abyss's Desktop Overhaul – 12 Anime Themes for Windows 11 in ONE Installer (Open Source)
```

## Beschreibung (zum Kopieren)

```
✦ Abyss's Desktop Overhaul – Ein Installer, 12 Anime-Themes, du entscheidest was installiert wird.

Komplettes, umkehrbares Windows-11-Overhaul: gläserne Taskbar, Startmenü mit Theme-Verlauf,
Explorer in Theme-Optik, saubere gerundete Fenster-Ränder in der Akzentfarbe, YASB Top-Bar,
Files Datei-Manager mit Sortier-Shortcuts, Sortier-Tools, Neon-Cursor und Steelar-Schrift.
Es wird NICHTS in C:\Windows gepatcht – alles liegt in HKCU, Windhawk und Per-User-Apps.

🔗 GitHub (Open Source, MIT): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul
⬇️ Release (ZIP): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/latest

▶ Was dich erwartet
• 12 Anime-Themes: Sakura Glass, Celestial Navy, Manga Pop, Lofi Blue Hour, Kawaii Pastel,
  Neon Tokyo Techwear, Ghibli Sky, Vaporwave Sapphire, Frosted Crystal, Sumi-e Midnight,
  Starlight Idol, Aqua Current
• 7 einzeln wählbare Komponenten: accent · windhawk · yasb · files · sortier · cursors · steelar
• Windhawk: 6 offizielle Mods, lokal kompiliert (Taskbar, Startmenü-Verlauf, Explorer,
  Benachrichtigungen, Settings, Window Border Customizer)
• YASB Top-Bar: Uhr, Wetter, Medien, CPU/RAM/Disk, Traffic, Lautstärke, Schnellsuche, Power
• Files: Details-Ansicht, Ordner zuerst, Filterleiste, Sortier-Toolbar, Alt+1…0 Shortcuts
• Sortier-Tools: nach Dateityp/Datum sortieren, Top-25-Dateien, Duplikate, leere Ordner, Undo
• Backup eingebaut: python installer.py --restore macht alles rückgängig
• GUI (Tkinter) + CLI, MIT-Lizenz – kein Systemdatei-Patch, kein Treiber

🚀 Installation
git clone https://github.com/L0stInTheAbyss/abyss-desktop-overhaul.git
cd abyss-desktop-overhaul
python installer.py

Voraussetzungen: Windows 11 (x64), Python 3.10+, winget. Ein UAC-Klick für die Windhawk-Phase.

⏱ Kapitel
0:00 Intro
0:05 Die 12 Themes
0:50 Was du bekommst – Komponenten, Windhawk, Files & Sortier-Tools
1:10 Sicher & umkehrbar + Download

🎨 Credits
Windhawk & Mods: m417z und Mitwirkende (ramensoftware/windhawk-mods) · YASB: amnweb (MIT) ·
Files: Files Community (MPL-2.0) · Steelar: Maknastudio (Free for personal use, 1001fonts) ·
Segoe Fluent Icons / Segoe UI Variable / Yu Gothic UI: Microsoft

#Windows11 #AnimeTheme #Vaporwave #DesktopOverhaul #OpenSource #Windhawk #YASB #Python
```

## Tags (Komma-getrennt, für das Tags-Feld)

```
windows 11, anime theme, desktop overhaul, windows customization, windhawk, yasb, files app,
vaporwave, vaporwave desktop, anime desktop, open source, python installer, glassmorphism,
mica, acrylic, cursor, start menu, taskbar, windows theme, desktop setup, rainmeter alternative
```

## Sichtbarkeit & Einstellungen

- **Sprache:** Deutsch · **Kategorie:** Wissenschaft & Technologie
- **Sichtbarkeit:** Öffentlich (oder erst „Nicht gelistet" zum Prüfen)
- **Zielgruppe:** Nicht „für Kinder gemacht"
- **Thumbnail:** `docs/promo/thumbnail.png` hochladen
- **Endscreen:** Abo-Button + Link zum GitHub-Repo (https://github.com/L0stInTheAbyss/abyss-desktop-overhaul)

## Hochladen (manuell, 2 Minuten)

1. [YouTube Studio](https://studio.youtube.com/) öffnen → **Erstellen → Videos hochladen**
2. `docs/promo/abyss-desktop-overhaul-trailer.mp4` auswählen
3. Titel + Beschreibung + Tags von oben einfügen, Thumbnail wählen, Sichtbarkeit setzen → **Veröffentlichen**
4. Video-URL anschließend in `README.md` (Abschnitt „🎬 Video") eintragen

## Automatisch per API (optional)

`scripts/upload_youtube.py` lädt das Video per YouTube Data API v3 hoch (OAuth-Desktop-Flow).
Voraussetzung: eigene Google-Cloud-`client_secret.json` (YouTube Data API v3 aktivieren,
OAuth-Client „Desktop-App") unter `%USERPROFILE%\Documents\YouTube\client_secret.json` ablegen.

```powershell
pip install google-auth-oauthlib google-api-python-client
python scripts/upload_youtube.py --privacy unlisted
```
