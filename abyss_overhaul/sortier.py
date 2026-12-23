"""Sortier-Tools: PowerShell helper (sort by type/date, big files, duplicates, empty folders, undo)
with desktop shortcut and classic shell context-menu entries (also shown in Files under 'Show more options')."""
from __future__ import annotations

import shutil
import winreg
from pathlib import Path

from . import util

HKCU = winreg.HKEY_CURRENT_USER
SCRIPT_DIR = util.DATA_DIR / "SortierTools"
SCRIPT = SCRIPT_DIR / "Sortier-Tools.ps1"

MENU = [
    ("01Dateityp", "Nach Dateityp sortieren", "SortByType", "shell32.dll,3"),
    ("02Datum", "Nach Datum sortieren (JJJJ-MM)", "SortByDate", "shell32.dll,3"),
    ("03GrosseDateien", "Groesste Dateien anzeigen", "BigFiles", "shell32.dll,24"),
    ("04Duplikate", "Doppelte Dateien finden", "Duplicates", "shell32.dll,21"),
    ("05LeereOrdner", "Leere Ordner entfernen", "EmptyFolders", "shell32.dll,32"),
    ("06Undo", "Letzte Sortierung rueckgaengig", "Undo", "shell32.dll,238"),
]
PARENTS = [
    (r"Software\Classes\Directory\shell\SortierTools", "%1"),
    (r"Software\Classes\Directory\Background\shell\SortierTools", "%V"),
]
PS_CMD = 'powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%s" -Action %s -Folder "%s"'


def _setval(key, name, value, typ=winreg.REG_SZ):
    winreg.SetValueEx(key, name, 0, typ, value)


def _delete_tree(path: str):
    try:
        with winreg.OpenKey(HKCU, path, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try:
                    sub = winreg.EnumKey(k, 0)
                except OSError:
                    break
                _delete_tree(path + "\\" + sub)
    except FileNotFoundError:
        return
    try:
        winreg.DeleteKey(HKCU, path)
    except OSError:
        pass


def register_context_menu(log=None):
    for path, ph in PARENTS:
        _delete_tree(path)
        with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as key:
            _setval(key, "MUIVerb", "Sortier-Tools")
            _setval(key, "Icon", r"%SystemRoot%\System32\shell32.dll,3")
            _setval(key, "SubCommands", "")
            _setval(key, "Position", "Top")
        for sid, label, action, icon in MENU:
            with winreg.CreateKeyEx(HKCU, f"{path}\\shell\\{sid}", 0, winreg.KEY_SET_VALUE) as sub:
                _setval(sub, "MUIVerb", label)
                _setval(sub, "Icon", r"%SystemRoot%\System32\\" + icon)
            with winreg.CreateKeyEx(HKCU, f"{path}\\shell\\{sid}\\command", 0, winreg.KEY_SET_VALUE) as cmd:
                _setval(cmd, "", PS_CMD % (SCRIPT, action, ph))
    if log:
        log("Kontextmenü 'Sortier-Tools' registriert (Ordner + freie Fläche, HKCU).")


def unregister_context_menu(log=None):
    for path, _ in PARENTS:
        _delete_tree(path)
    if log:
        log("Kontextmenü 'Sortier-Tools' entfernt.")


def desktop_shortcut(log=None):
    lnk = Path.home() / "Desktop" / "Sortier-Tools.lnk"
    ps = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$l = $ws.CreateShortcut('{lnk}'); "
        "$l.TargetPath = \"$env:SystemRoot\\System32\\WindowsPowerShell\\v1.0\\powershell.exe\"; "
        f"$l.Arguments = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File \"{SCRIPT}\"'; "
        f"$l.WorkingDirectory = '{SCRIPT_DIR}'; "
        "$l.IconLocation = \"$env:SystemRoot\\System32\\shell32.dll,3\"; "
        "$l.Description = 'Sortier-Tools: Ordner nach Dateityp/Datum sortieren, grosse und doppelte Dateien finden'; $l.Save()"
    )
    rc, out = util.run_ps(ps, timeout=30)
    if log:
        log("Desktop-Verknüpfung 'Sortier-Tools': " + ("OK" if rc == 0 else out.strip()[:120]))


def install(log=None, shortcut=True, context_menu=True):
    util.ensure_dir(SCRIPT_DIR)
    shutil.copy2(util.ASSETS / "sortier" / "Sortier-Tools.ps1", SCRIPT)
    if log:
        log(f"Sortier-Tools installiert: {SCRIPT}")
    if shortcut:
        desktop_shortcut(log)
    if context_menu:
        register_context_menu(log)


def uninstall(log=None, remove_shortcut=True):
    unregister_context_menu(log)
    if remove_shortcut:
        try:
            (Path.home() / "Desktop" / "Sortier-Tools.lnk").unlink()
        except OSError:
            pass
