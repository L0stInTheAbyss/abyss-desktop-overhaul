#!/usr/bin/env python3
"""Auto-Theme nach Uhrzeit: 08:00 helles Theme (Sakura Glass), 20:00 Vaporwave Sapphire.

Registriert zwei taegliche Aufgaben in der Windows-Aufgabenplanung (aktueller Benutzer,
keine Adminrechte noetig). Entfernen mit --uninstall.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SWITCHER = ROOT / "switcher.pyw"
DAY = ("Abyss Auto Theme - Day", "01", "08:00")
NIGHT = ("Abyss Auto Theme - Night", "08", "20:00")


def _ps(script: str) -> int:
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script], capture_output=True, text=True)
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.returncode != 0 and r.stderr.strip():
        print(r.stderr.strip(), file=sys.stderr)
    return r.returncode


def _register(name: str, theme: str, at: str) -> int:
    pyw = Path(sys.executable).with_name("pythonw.exe")
    exe = str(pyw if pyw.exists() else Path(sys.executable))
    arg = f'"{SWITCHER}" --theme {theme}'
    ps = (
        f"$a = New-ScheduledTaskAction -Execute '{exe}' -Argument '{arg}' -WorkingDirectory '{ROOT}'; "
        f"$t = New-ScheduledTaskTrigger -Daily -At '{at}'; "
        "$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable; "
        f"Register-ScheduledTask -TaskName '{name}' -Action $a -Trigger $t -Settings $s -Force | Out-Null; "
        f"Write-Output 'registered: {name} @ {at} -> Theme {theme}'"
    )
    return _ps(ps)


def _unregister(name: str) -> int:
    return _ps(f"Unregister-ScheduledTask -TaskName '{name}' -Confirm:$false -ErrorAction SilentlyContinue; Write-Output 'removed: {name}'")


def main() -> int:
    ap = argparse.ArgumentParser(description="Abyss Auto-Theme")
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()
    if args.uninstall:
        return max(_unregister(DAY[0]), _unregister(NIGHT[0]))
    if args.status:
        return _ps("Get-ScheduledTask -TaskName 'Abyss Auto Theme*' -ErrorAction SilentlyContinue | Select-Object TaskName,State | Format-Table -AutoSize | Out-String")
    return max(_register(*DAY), _register(*NIGHT))


if __name__ == "__main__":
    sys.exit(main())
