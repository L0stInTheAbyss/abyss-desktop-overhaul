#!/usr/bin/env python3
"""Make the Files app the default handler for folders, drives and This PC (per-user, reversible).

Writes HKCU\\Software\\Classes\\{{Folder,Directory,Drive}}\\shell + the This PC CLSID to a custom
'openinfiles' verb that launches `files-stable.exe`, and stores the previous values in
%LOCALAPPDATA%\\AbyssDesktopOverhaul\\backup\\files_default.json.
"""
from __future__ import annotations

import json
import os
import sys
import winreg
from pathlib import Path

HKCU = winreg.HKEY_CURRENT_USER
FILES_EXE = str(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "WindowsApps" / "files-stable.exe")
BACKUP = Path(os.environ["LOCALAPPDATA"]) / "AbyssDesktopOverhaul" / "backup" / "files_default.json"
THIS_PC = r"Software\Classes\CLSID\{20D04FE0-3AEA-1069-A2D8-08002B30309D}\shell"
SHELL_ROOTS = [r"Software\Classes\Folder\shell", r"Software\Classes\Directory\shell", r"Software\Classes\Drive\shell"]


def setdef(path: str, value: str) -> None:
    with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, "", 0, winreg.REG_SZ, value)


def backup_default(bk: dict, path: str) -> None:
    key = "default:" + path
    if key in bk:
        return
    try:
        with winreg.OpenKey(HKCU, path) as k:
            v, t = winreg.QueryValueEx(k, "")
            bk[key] = {"exists": True, "value": v, "type": t}
    except FileNotFoundError:
        bk[key] = {"exists": False}
    except OSError:
        bk[key] = {"exists": True, "value": None}


def main() -> int:
    if not Path(FILES_EXE).exists():
        print("Files app alias not found:", FILES_EXE)
        return 2
    BACKUP.parent.mkdir(parents=True, exist_ok=True)
    bk = json.loads(BACKUP.read_text(encoding="utf-8")) if BACKUP.exists() else {}
    for root in SHELL_ROOTS + [THIS_PC]:
        backup_default(bk, root)
    for root in SHELL_ROOTS:
        setdef(root, "openinfiles")
        setdef(root + r"\openinfiles", "In Files öffnen")
        setdef(root + r"\openinfiles\command", f'"{FILES_EXE}" "%1"')
    setdef(THIS_PC, "openinfiles")
    setdef(THIS_PC + r"\openinfiles", "In Files öffnen")
    setdef(THIS_PC + r"\openinfiles\command", f'"{FILES_EXE}" "shell:MyComputerFolder"')
    BACKUP.write_text(json.dumps(bk, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Files is now the default handler for folders, drives and This PC.")
    print("Backup:", BACKUP)
    return 0


if __name__ == "__main__":
    sys.exit(main())
