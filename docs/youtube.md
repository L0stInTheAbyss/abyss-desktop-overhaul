# YouTube Upload – Abyss's Desktop Overhaul

**Video:** [`docs/promo/abyss-desktop-overhaul-trailer.mp4`](promo/abyss-desktop-overhaul-trailer.mp4)
(1920×1080, 30 fps, 1:21 min, H.264/AAC, ~3.3 MB, English text slides, synthesized synthwave loop, no voice-over)

**Thumbnail:** [`docs/promo/thumbnail.png`](promo/thumbnail.png) (1280×720, title card frame)

## Title

```
Abyss's Desktop Overhaul – 12 Anime Themes for Windows 11 in ONE Installer (Open Source)
```

## Description (copy & paste)

```
✦ Abyss's Desktop Overhaul – one installer, 12 anime themes, you pick what gets installed.

A complete, reversible Windows 11 overhaul: glassy taskbar, Start menu with a theme gradient,
Explorer in theme glass, clean rounded window borders in your accent color, a YASB top bar,
the Files file manager with sorting shortcuts, Sortier-Tools, neon cursors and the Steelar font.
NOTHING in C:\Windows is patched – everything lives in HKCU, Windhawk and per-user apps.

🔗 GitHub (open source, MIT): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul
⬇️ Releases (ZIP): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/latest

▶ What you get
• 12 anime themes: Sakura Glass, Celestial Navy, Manga Pop, Lofi Blue Hour, Kawaii Pastel,
  Neon Tokyo Techwear, Ghibli Sky, Vaporwave Sapphire, Frosted Crystal, Sumi-e Midnight,
  Starlight Idol, Aqua Current
• 7 selectable components: accent · windhawk · yasb · files · sortier · cursors · steelar
• Windhawk: 12 official mods compiled locally (taskbar, Start menu gradient, Explorer,
  notifications, Settings, window borders, acrylic Task Manager + tab animation, Brave tabs)
• YASB top bar: clock, weather, media, CPU/RAM/disk, traffic, volume, quick launcher, power
• Files: details view, folders first, filter bar, sort toolbar, Alt+1…0 shortcuts
• Sortier-Tools: sort by type/date, top 25 files, duplicates, empty folders, undo
• Built-in backup: python installer.py --restore reverts everything
• GUI (Tkinter) + CLI, MIT license – no system file patches, no driver

🚀 Install
git clone https://github.com/L0stInTheAbyss/abyss-desktop-overhaul.git
cd abyss-desktop-overhaul
python installer.py

Requirements: Windows 11 (x64), Python 3.10+, winget. One UAC click for the Windhawk phase.

⏱ Chapters
0:00 Intro
0:05 The 12 Themes
0:50 What you get – components, Windhawk, Files & Sortier-Tools
1:10 Safe & reversible + download

🎨 Credits
Windhawk & mods by m417z and contributors (ramensoftware/windhawk-mods) · YASB by amnweb (MIT) ·
Files by the Files Community (MPL-2.0) · Steelar by Maknastudio (free for personal use, 1001fonts) ·
Segoe Fluent Icons / Segoe UI Variable / Yu Gothic UI by Microsoft

#Windows11 #AnimeTheme #Vaporwave #DesktopOverhaul #OpenSource #Windhawk #YASB #Python
```

## Tags

```
windows 11, anime theme, desktop overhaul, windows customization, windhawk, yasb, files app,
vaporwave, vaporwave desktop, anime desktop, open source, python installer, glassmorphism,
mica, acrylic, cursor, start menu, taskbar, windows theme, desktop setup, rainmeter alternative
```

## Settings

- **Language:** English · **Category:** Science & Technology
- **Visibility:** Public (or Unlisted first)
- **Audience:** Not made for kids
- **Thumbnail:** `docs/promo/thumbnail.png`
- **End screen:** Subscribe button + link to https://github.com/L0stInTheAbyss/abyss-desktop-overhaul

## Upload manually (2 minutes)

1. Open [YouTube Studio](https://studio.youtube.com/) → **Create → Upload videos**
2. Select `docs/promo/abyss-desktop-overhaul-trailer.mp4`
3. Paste title, description and tags from above, choose the thumbnail, set visibility → **Publish**

## Upload automatically via API (optional)

`scripts/upload_youtube.py` uploads the video through the YouTube Data API v3 (OAuth desktop flow).
Requirements: your own Google Cloud `client_secret.json` (enable YouTube Data API v3, OAuth client
type "Desktop app", add your Google account as test user) saved as
`%USERPROFILE%\Documents\YouTube\client_secret.json`.

```powershell
pip install google-auth-oauthlib google-api-python-client
python scripts/upload_youtube.py --privacy unlisted
```
