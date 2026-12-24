import json, os, winreg
from pathlib import Path
HKCU = winreg.HKEY_CURRENT_USER
bk_path = Path(os.environ["LOCALAPPDATA"]) / "AbyssDesktopOverhaul" / "backup" / "search_web.json"
bk = json.loads(bk_path.read_text(encoding="utf-8")) if bk_path.exists() else {}

settings = [
    (r"Software\Policies\Microsoft\Windows\Explorer", "DisableSearchBoxSuggestions", 1, winreg.REG_DWORD),
    (r"Software\Policies\Microsoft\Windows\Windows Search", "DisableWebSearch", 1, winreg.REG_DWORD),
    (r"Software\Policies\Microsoft\Windows\Windows Search", "ConnectedSearchUseWeb", 0, winreg.REG_DWORD),
    (r"Software\Policies\Microsoft\Windows\Windows Search", "AllowCortana", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\Search", "BingSearchEnabled", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\Search", "CortanaConsent", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\Search", "AllowCortana", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\Search", "ConnectedSearchUseWeb", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\Search", "DisableWebSearch", 1, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\SearchSettings", "IsDynamicSearchBoxEnabled", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\SearchSettings", "IsMSACloudSearchEnabled", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\SearchSettings", "IsAADCloudSearchEnabled", 0, winreg.REG_DWORD),
    (r"Software\Microsoft\Windows\CurrentVersion\SearchSettings", "IsDeviceSearchHistoryEnabled", 0, winreg.REG_DWORD),
]
for path, name, val, typ in settings:
    key_id = path + "|" + name
    if key_id not in bk:
        try:
            with winreg.OpenKey(HKCU, path) as k:
                v, t = winreg.QueryValueEx(k, name); bk[key_id] = {"exists": True, "value": v, "type": t}
        except FileNotFoundError:
            bk[key_id] = {"exists": False}
    with winreg.CreateKeyEx(HKCU, path, 0, winreg.KEY_SET_VALUE) as k:
        winreg.SetValueEx(k, name, 0, typ, val)
bk_path.parent.mkdir(parents=True, exist_ok=True)
bk_path.write_text(json.dumps(bk, ensure_ascii=False, indent=1), encoding="utf-8")
print("web/cloud search disabled in HKCU; backup:", bk_path)
