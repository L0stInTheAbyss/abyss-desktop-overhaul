"""Small helpers: paths, downloads, winget, PowerShell and UAC elevation."""
from __future__ import annotations

import ctypes
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

APP_NAME = "AbyssDesktopOverhaul"
LOCAL = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local")))
DATA_DIR = LOCAL / APP_NAME
BACKUP_DIR = DATA_DIR / "backup"
ASSETS = Path(__file__).resolve().parent / "assets"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AbyssDesktopOverhaul/1.0"


def ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def run(cmd, timeout=None, cwd=None, check=False):
    """Run a command, return (returncode, combined output)."""
    try:
        p = subprocess.run(cmd, cwd=cwd, timeout=timeout, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", shell=isinstance(cmd, str))
        out = (p.stdout or "") + (("\n" + p.stderr) if p.stderr else "")
        if check and p.returncode != 0:
            raise RuntimeError(f"command failed ({p.returncode}): {cmd}\n{out[-2000:]}")
        return p.returncode, out
    except FileNotFoundError as e:
        return 127, str(e)
    except subprocess.TimeoutExpired as e:
        return 124, f"timeout: {e}"


def run_ps(command: str, timeout=180):
    return run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", command], timeout=timeout)


def write_ps(script: str, name: str = "task.ps1") -> Path:
    """Write a UTF-8 with BOM PowerShell script (so PS 5.1 reads umlauts correctly)."""
    p = ensure_dir(DATA_DIR / "tmp") / name
    p.write_text(script, encoding="utf-8-sig")
    return p


def download(url: str, dest: Path, timeout=120) -> Path:
    ensure_dir(dest.parent)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(65536)
            if not chunk:
                break
            f.write(chunk)
    return dest


def winget_available() -> bool:
    return run(["winget", "--version"], timeout=30)[0] == 0


def winget_install(pkg_id: str, timeout=600, log=None):
    """Install a package via winget (non-interactive). Returns (ok, output)."""
    if not winget_available():
        return False, "winget not found"
    cmd = ["winget", "install", "--id", pkg_id, "--source", "winget", "--exact",
           "--accept-package-agreements", "--accept-source-agreements", "--disable-interactivity"]
    if log:
        log(f"winget install {pkg_id} ...")
    rc, out = run(cmd, timeout=timeout)
    ok = rc == 0 or "already installed" in out.lower() or "bereits installiert" in out.lower()
    return ok, out


def run_elevated_ps(script_path: Path, args: str = "", log_path: Path | None = None,
                    marker: str = "__PHASE_DONE__", timeout: int = 900, log=None) -> bool:
    """Start a PowerShell script elevated (UAC) and wait for the marker in its log."""
    ensure_dir(script_path.parent)
    if log_path is None:
        log_path = script_path.with_suffix(".log")
    try:
        if log_path.exists():
            log_path.unlink()
    except OSError:
        pass
    params = f'-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{script_path}"'
    if args:
        params += " " + args
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", "powershell.exe", params, None, 0)
    if rc <= 32:
        if log:
            log("UAC abgebrochen oder nicht erlaubt (Code %s)" % rc)
        return False
    if log:
        log("Warte auf erhöhte Installation (UAC bestätigen) ...")
    start = time.time()
    last_size = 0
    marker_lines = 0
    while time.time() - start < timeout:
        time.sleep(1.0)
        if log_path.exists():
            try:
                txt = log_path.read_text(encoding="utf-8-sig", errors="replace")
            except OSError:
                continue
            if log and len(txt) > last_size:
                new = txt[last_size:]
                last_size = len(txt)
                for line in new.splitlines():
                    if line.strip() and not line.strip().startswith(marker):
                        log("  [elevated] " + line.strip()[:200])
            for line in txt.splitlines():
                if line.startswith(marker):
                    return line.strip().split()[-1].upper() == "OK"
            # no elevated powershell running anymore and no marker -> UAC denied or crash
            if time.time() - start > 6:
                _, out2 = run(["powershell.exe", "-NoProfile", "-Command",
                               "(Get-CimInstance Win32_Process -Filter \"Name='powershell.exe'\" | Where-Object { $_.CommandLine -like '*" + script_path.name + "*' } | Measure-Object).Count"], timeout=30)
                try:
                    if int(out2.strip().splitlines()[-1]) == 0:
                        marker_lines += 1
                    else:
                        marker_lines = 0
                    if marker_lines >= 2:
                        if log:
                            log("Erhöhter Prozess beendet ohne Abschlussmarkierung (UAC abgebrochen?).")
                        return False
                except Exception:
                    pass
    if log:
        log("Timeout beim Warten auf die erhöhte Installation.")
    return False


def save_json(path: Path, data):
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_json(path: Path, default=None):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default
