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
  python scripts/upload_youtube.py --privacy public --client-secret "C:\path\client_secret.json"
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

TITLE = "Abyss's Desktop Overhaul – 12 Anime Themes for Windows 11 in ONE Installer (Open Source)"
DESCRIPTION = """✦ Abyss's Desktop Overhaul – one installer, 12 anime themes, you pick what gets installed.

A complete, reversible Windows 11 overhaul: glassy taskbar, Start menu with a theme gradient,
Explorer in theme glass, clean rounded window borders in your accent color, a YASB top bar,
the Files file manager with sorting shortcuts, Sortier-Tools, neon cursors and the Steelar font.
NOTHING in C:\\Windows is patched – everything lives in HKCU, Windhawk and per-user apps.

🔗 GitHub (open source, MIT): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul
⬇️ Releases (ZIP): https://github.com/L0stInTheAbyss/abyss-desktop-overhaul/releases/latest

▶ What you get
• 12 anime themes: Sakura Glass, Celestial Navy, Manga Pop, Lofi Blue Hour, Kawaii Pastel,
  Neon Tokyo Techwear, Ghibli Sky, Vaporwave Sapphire, Frosted Crystal, Sumi-e Midnight,
  Starlight Idol, Aqua Current
• 7 selectable components: accent · windhawk · yasb · files · sortier · cursors · steelar
• Windhawk: 10 official mods compiled locally (taskbar, Start menu gradient, Explorer,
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

#Windows11 #AnimeTheme #Vaporwave #DesktopOverhaul #OpenSource #Windhawk #YASB #Python"""

TAGS = ["windows 11", "anime theme", "desktop overhaul", "windows customization", "windhawk", "yasb",
        "files app", "vaporwave", "vaporwave desktop", "anime desktop", "open source", "python installer",
        "glassmorphism", "mica", "acrylic", "cursor", "start menu", "taskbar", "windows theme",
        "desktop setup", "rainmeter alternative"]


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", default=str(DEFAULT_VIDEO))
    ap.add_argument("--thumbnail", default=str(DEFAULT_THUMB))
    ap.add_argument("--client-secret", default=str(DEFAULT_SECRET))
    ap.add_argument("--token", default=str(TOKEN_PATH))
    ap.add_argument("--privacy", choices=["public", "unlisted", "private"], default="unlisted")
    ap.add_argument("--title", default=TITLE)
    ap.add_argument("--description-file", default="")
    ap.add_argument("--no-thumbnail", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    video = Path(args.video)
    secret = Path(args.client_secret)
    token_path = Path(args.token)
    if not video.is_file():
        sys.exit(f"Video not found: {video}")
    description = Path(args.description_file).read_text(encoding="utf-8") if args.description_file else DESCRIPTION
    if args.dry_run:
        print("Title:", args.title)
        print("Video:", video, video.stat().st_size, "bytes")
        print("Thumbnail:", args.thumbnail, Path(args.thumbnail).is_file())
        print("Privacy:", args.privacy)
        print("Description chars:", len(description))
        return 0
    if not secret.is_file():
        sys.exit(f"client_secret.json not found: {secret}\nSee docs/youtube.md for setup instructions.")

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.oauth2.credentials import Credentials
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError:
        sys.exit("Please install first:  pip install google-auth-oauthlib google-api-python-client")

    creds = None
    if token_path.is_file():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        except Exception:
            creds = None
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(secret), SCOPES)
            print("Opening browser for Google sign-in ... (choose account, click 'Allow')", flush=True)
            creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
        token_path.parent.mkdir(parents=True, exist_ok=True)
        token_path.write_text(creds.to_json(), encoding="utf-8")
        print("Token saved:", token_path, flush=True)

    youtube = build("youtube", "v3", credentials=creds)
    body = {
        "snippet": {
            "title": args.title[:100],
            "description": description[:4900],
            "tags": TAGS,
            "categoryId": "28",          # Science & Technology
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": args.privacy,
            "selfDeclaredMadeForKids": False,
        },
    }
    print("Uploading:", video.name, "-> privacy:", args.privacy, flush=True)
    media = MediaFileUpload(str(video), chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  progress: {int(status.progress() * 100)} %", flush=True)
    vid = response["id"]
    print("VIDEO_ID:", vid, flush=True)
    print("URL: https://youtu.be/" + vid, flush=True)

    thumb = Path(args.thumbnail)
    if thumb.is_file() and not args.no_thumbnail:
        try:
            youtube.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb), mimetype="image/png")).execute()
            print("Thumbnail set:", thumb.name, flush=True)
        except Exception as e:
            print("Thumbnail failed (channel verification?):", e, flush=True)
    print("DONE", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
