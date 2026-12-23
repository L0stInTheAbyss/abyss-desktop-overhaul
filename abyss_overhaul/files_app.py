"""Files (files.community) - install, theme colours, sorting shortcuts and toolbar."""
from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path

from . import themes, util

PACKAGES = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Packages"

SHORTCUTS = [
    ("SortByName", "Alt+Number1"),
    ("SortByDateModified", "Alt+Number2"),
    ("SortBySize", "Alt+Number3"),
    ("SortByType", "Alt+Number4"),
    ("ToggleSortDirection", "Alt+Number5"),
    ("SortFoldersFirst", "Alt+Number6"),
    ("SortFilesFirst", "Alt+Number7"),
    ("SortFilesAndFoldersTogether", "Alt+Number8"),
    ("ToggleDualPane", "Alt+Number9"),
    ("ToggleFilterHeader", "Alt+Number0"),
]


def package_dir() -> Path | None:
    for p in PACKAGES.glob("Files_*"):
        if p.is_dir():
            return p
    return None


def settings_path() -> Path | None:
    p = package_dir()
    if not p:
        return None
    return p / "LocalState" / "settings" / "user_settings.json"


def _kill_files():
    util.run(["taskkill", "/IM", "Files.exe", "/F"], timeout=15)


def ensure_installed(log=None):
    if package_dir():
        return True
    if log:
        log("Files (files.community) wird über winget installiert ...")
    ok, out = util.winget_install("FilesCommunity.Files", log=log)
    if not ok and not package_dir():
        raise RuntimeError("Files konnte nicht installiert werden.\n" + out[-600:])
    return True


def _launch_once(log=None):
    p = package_dir()
    if not p:
        return
    family = p.name  # e.g. Files_1y0xx7n9077q4
    if log:
        log("Files einmal starten, damit die Einstellungen angelegt werden ...")
    util.run(["explorer.exe", rf"shell:AppsFolder\{family}!App"], timeout=20)
    time.sleep(10)
    _kill_files()
    time.sleep(1.5)


def backup(log=None):
    sp = settings_path()
    if sp and sp.exists():
        dst = util.ensure_dir(util.BACKUP_DIR / "files") / "user_settings.backup.json"
        if not dst.exists():
            shutil.copy2(sp, dst)
            if log:
                log(f"Files-Einstellungen gesichert: {dst}")


def _code(c, show_icon=True, show_label=False):
    return {"CommandCode": c, "ShowIcon": show_icon, "ShowLabel": show_label}


def _group(g, show_icon=True, show_label=True):
    return {"CommandGroup": g, "ShowIcon": show_icon, "ShowLabel": show_label}


def toolbar():
    sep = _code("Separator", False, False)
    return {
        "AlwaysVisible": [
            _group("NewItem", True, True), sep,
            _code("CutItem"), _code("CopyItem"), _code("PasteItem"), _code("Rename"),
            _code("ShareItem"), _code("DeleteItem"), _code("OpenProperties"),
            sep,
            _code("SortByName"), _code("SortByDateModified"), _code("SortBySize"), _code("SortByType"),
            _code("ToggleSortDirection"),
            sep,
            _code("SortFoldersFirst"), _code("ToggleDualPane"), _code("ToggleFilterHeader"),
        ],
        "ArchiveFiles": [_group("Extract", True, True)],
        "BatchFiles": [_code("EditInNotepad", True, True)],
        "PowerShellFiles": [_code("RunWithPowershell", True, True)],
        "ImageFiles": [_group("SetAs", True, True), _code("RotateLeft", True, True), _code("RotateRight", True, True)],
        "MediaFiles": [_code("PlayAll", True, True)],
        "FontFiles": [_code("InstallFont", True, True)],
        "DriverFiles": [_code("InstallInfDriver", True, True)],
        "CertificateFiles": [_code("InstallCertificate", True, True)],
        "RecycleBin": [_code("EmptyRecycleBin", True, True), _code("RestoreAllRecycleBin", True, True), _code("RestoreRecycleBin", True, True)],
        "OtherContexts": [],
    }


def apply(theme: dict, log=None, dual_pane=False, shortcuts=True, filter_header=True):
    ensure_installed(log)
    sp = settings_path()
    if sp is None:
        raise RuntimeError("Files-Einstellungsordner nicht gefunden.")
    _kill_files()
    time.sleep(1.5)
    if not sp.exists():
        _launch_once(log)
    backup(log)
    if sp.exists():
        try:
            data = json.loads(sp.read_text(encoding="utf-8"))
        except Exception:
            data = {}
    else:
        util.ensure_dir(sp.parent)
        data = {}
    data.update({
        "AppThemeMode": "Dark" if theme["mode"] == "dark" else "Light",
        "AppThemeBackdropMaterial": 3,  # Acrylic
        "AppThemeFontFamily": "Segoe UI Variable",
    })
    data.update(themes.files_colors(theme))
    data.update({
        "IsSidebarOpen": True, "SidebarWidth": 255, "IsInfoPaneEnabled": False,
        "ShowToolbar": True, "ShowTabActions": True, "ShowStatusBar": True, "StatusCenterVisibility": 0,
        "DefaultLayoutMode": 0,            # Details
        "DefaultSortOption": 0,            # Name
        "DefaultSortColumnId": "",
        "DefaultGroupOption": 0,
        "DefaultDirectorySortDirection": 0,
        "DefaultSortDirectoriesAlongsideFiles": False,
        "DefaultSortFilesFirst": False,    # folders first
        "ShowFilterHeader": bool(filter_header),
        "ShowDateColumn": True, "ShowTypeColumn": True, "ShowSizeColumn": True, "ShowFileTagColumn": True,
        "ShowDateCreatedColumn": False, "DetailsViewSize": 2,
        "ShowHiddenItems": False, "ShowFileExtensions": True, "EnableSmoothScrolling": True,
        "AlwaysOpenDualPaneInNewTab": bool(dual_pane),
        "ShellPaneArrangementOption": 2,
        "ContinueLastSessionOnStartUp": True,
        "ShowPinnedSection": True, "ShowLibrarySection": False, "ShowDrivesSection": True,
        "ShowCloudDrivesSection": True, "ShowNetworkSection": True, "ShowWslSection": False,
        "ShowFileTagsSection": True, "HasClickedReviewPrompt": True, "HasClickedSponsorPrompt": True,
    })
    if shortcuts:
        data["ActionsV2"] = [{"CommandCode": c, "CommandParameter": "", "KeyBinding": k} for c, k in SHORTCUTS]
    data["CustomToolbarItems"] = toolbar()
    sp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    if log:
        log("Files konfiguriert: Theme-Farben, Details-Ansicht, Ordner zuerst, Filterleiste, Sortier-Toolbar"
            + (", Alt+1…0 Shortcuts" if shortcuts else "") + ".")


def restore(log=None):
    b = util.BACKUP_DIR / "files" / "user_settings.backup.json"
    sp = settings_path()
    if not sp:
        return False
    _kill_files()
    time.sleep(1.5)
    if b.exists():
        shutil.copy2(b, sp)
        if log:
            log("Files-Einstellungen aus Backup wiederhergestellt.")
        return True
    if log:
        log("Kein Files-Backup gefunden.")
    return False


def shortcut(log=None):
    """Desktop shortcut 'Dateien (Files)'."""
    p = package_dir()
    if not p:
        return
    family = p.name
    desktop = Path.home() / "Desktop"
    lnk = desktop / "Dateien (Files).lnk"
    ps = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$l = $ws.CreateShortcut('{lnk}'); "
        "$l.TargetPath = 'explorer.exe'; "
        f"$l.Arguments = 'shell:AppsFolder\\{family}!App'; "
        "$l.Description = 'Moderner Datei-Manager Files'; $l.Save()"
    )
    rc, out = util.run_ps(ps, timeout=30)
    if log:
        log("Desktop-Verknüpfung 'Dateien (Files)': " + ("OK" if rc == 0 else out.strip()[:120]))
