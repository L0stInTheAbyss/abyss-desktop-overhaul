#!/usr/bin/env python3
r"""Upload the promo trailer to YouTube via the YouTube Data API v3 (OAuth desktop flow).

One-time setup (Google Cloud, free):
  1. https://console.cloud.google.com/ -> create a project
  2. APIs & Services -> Library -> enable "YouTube Data API v3"
  3. OAuth consent screen (External, Testing) -> add your own Google account as test user
  4. Credentials -> Create credentials -> OAuth client ID -> type "Desktop app" -> download JSON
  5. Save it as  %USERPROFILE%\Documents\YouTube\client_secret.json  (do NOT commit it)

Dependencies:  pip install google-auth-oauthlib google-api-python-client
Usage:
  python scripts/upload_youtube.py --privacy unlisted
  python scripts/upload_youtube.py --privacy public --title-file docs/youtube-title.txt
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VIDEO = ROOT / "docs" / "promo" / "abyss-desktop-overhaul-trailer.mp4"
DEFAULT_THUMB = ROOT / "docs" / "promo" / "thumbnail.png"
YOUTUBE_DIR = Path.home() / "Documents" / "YouTube"
DEFAULT_SECRET = YOUTUBE_DIR / "client_secret.json"
TOKEN_PATH = YOUTUBE_DIR / "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

TITLE = "Abyss's Desktop Overhaul – 12 Anime-Themes für Windows 11 in EINEM Installer (Open Source)"
DESCRIPTION = """✦ Abyss's Desktop Overhaul – Ein Installer, 12 Anime-Themes, du entscheidest was installiert wird.

Komplettes, umkehrbares Windows-11-Overhaul: gläserne Taskbar, Startmenü mit Theme-Verlauf,
Explorer in Theme-Optik, saubere gerundete Fenster-Ränder in der Akzentfarbe, YASB Top-Bar,
Files Datei-Manager mit Sortier-Shortcuts, Sortier-Tools, Neon-Cursor und Steelar-Schrift.
Es wird NICHTS in C:\\Windows gepatcht – alles liegt in HKCU, Windhawk und Per-User-Apps.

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

#Windows11 #AnimeTheme #Vaporwave #DesktopOverhaul #OpenSource #Windhawk #YASB #Python"""

TAGS = ["windows 11", "anime theme", "desktop overhaul", "windows customization", "windhawk", "yasb",
        "files app", "vaporwave", "vaporwave desktop", "anime desktop", "open source", "python installer",
        "glassmorphism", "mica", "acrylic", "cursor", "start menu", "taskbar", "windows theme",
        "desktop setup", "rainmeter alternative"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default=str(DEFAULT_VIDEO))
    ap.add_argument("--thumbnail", default=str(DEFAULT_THUMB))
    ap.add_argument("--client-secret", default=str(DEFAULT_SECRET))
    ap.add_argument("--privacy", choices=["public", "unlisted", "private"], default="unlisted")
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--description-file", default="")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    video = Path(args.video)
    secret = Path(args.client_secret)
    if not video.is_file():
        sys.exit(f"Video nicht gefunden: {video}")
    description = Path(args.description_file).read_text(encoding="utf-8") if args.description_file else DESCRIPTION
    if args.dry_run:
        print("Title:", args.title)
        print("Video:", video, video.stat().st_size, "bytes")
        print("Thumbnail:", args.thumbnail, Path(args.thumbnail).is_file())
        print("Privacy:", args.privacy)
        print("Description chars:", len(description))
        return 0
    if not secret.is_file():
        sys.exit(f"client_secret.json nicht gefunden: {secret}\nSiehe Anleitung oben / docs/youtube.md")

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError:
        sys.exit("Bitte zuerst installieren:  pip install google-auth-oauthlib google-api-python-client")

    creds = None
    if TOKEN_PATH.is_file():
        try:
            creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
        except Exception:
            creds = None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
            print("Browser öffnet sich für die Google-Anmeldung ... (Konto wählen, 'Zugriff zulassen' klicken)")
            creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
        TOKEN_PATH.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
        print("Token gespeichert:", TOKEN_PATH)

    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": args.title[:100],
            "description": description[:4900],
            "tags": TAGS,
            "categoryId": "28",          # Science & Technology
            "defaultLanguage": "de",
            "defaultAudioLanguage": "de",
        },
        "status": {
            "privacyStatus": args.privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    print("Lade hoch:", video.name, "-> privacy:", args.privacy)
    media = MediaFileUpload(str(video), chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Fortschritt: {int(status.progress() * 100)} %")
    vid = response["id"]
    print("VIDEO_ID:", vid)
    print("URL: https://youtu.be/" + vid)

    thumb = Path(args.thumbnail)
    if thumb.is_file():
        try:
            youtube.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/png")).execute()
            print("Thumbnail gesetzt:", thumb.name)
        except Exception as e:
            print("Thumbnail fehlgeschlagen:", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
