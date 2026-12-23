param(
    [Parameter(Mandatory = $true)][string]$ConfigPath,
    [Parameter(Mandatory = $true)][string]$LogPath
)
$ErrorActionPreference = 'Continue'
$marker = '__PHASE_DONE__'

function Log([string]$m) {
    Add-Content -Path $LogPath -Value ("[{0}] {1}" -f (Get-Date -Format 'HH:mm:ss'), $m) -Encoding UTF8
}

try {
    $cfg = Get-Content -Path $ConfigPath -Raw -Encoding UTF8 | ConvertFrom-Json
    Log "Windhawk-Phase gestartet ($($cfg.mods.Count) Mods)"

    # ---- 1. install Windhawk if missing ----
    $wh = 'C:\Program Files\Windhawk'
    if (-not (Test-Path (Join-Path $wh 'windhawk.exe'))) {
        Log 'Windhawk nicht gefunden - Installation via winget ...'
        $tmpLog = Join-Path $env:TEMP 'wh_winget.log'
        & winget install --id RamenSoftware.Windhawk --source winget --exact --accept-package-agreements --accept-source-agreements --silent --disable-interactivity *> $tmpLog
        Log ("winget ExitCode: " + $LASTEXITCODE)
        if (-not (Test-Path (Join-Path $wh 'windhawk.exe'))) {
            Log 'Windhawk-Installation fehlgeschlagen.'
            "$marker FAILED" | Add-Content -Path $LogPath -Encoding UTF8
            exit 1
        }
    }
    Log 'Windhawk ist installiert.'

    $compiler = Join-Path $wh 'Compiler'
    $clang = Join-Path $compiler 'bin\clang++.exe'
    $engineRoot = Join-Path $wh 'Engine'
    $engineDir = Get-ChildItem -Path $engineRoot -Directory | Where-Object { Test-Path (Join-Path $_.FullName '64\windhawk.lib') } |
        Sort-Object Name -Descending | Select-Object -First 1
    if (-not $engineDir) { Log 'Engine-Verzeichnis mit windhawk.lib nicht gefunden.'; "$marker FAILED" | Add-Content -Path $LogPath -Encoding UTF8; exit 1 }
    $engineLib = Join-Path $engineDir.FullName '64\windhawk.lib'
    Log ("Compiler: " + $clang + "  |  Engine: " + $engineDir.Name)

    $appData = 'C:\ProgramData\Windhawk'
    $engineMods = Join-Path $appData 'Engine\Mods\64'
    $sourcesDir = Join-Path $appData 'ModsSource'
    $regBase = 'HKLM:\SOFTWARE\Windhawk\Engine\Mods'
    New-Item -ItemType Directory -Force -Path $engineMods, $sourcesDir | Out-Null

    # ---- 2. compiler runtime libs ----
    $bin = Join-Path $compiler 'x86_64-w64-mingw32\bin'
    $libs = @(
        @{ Src = (Join-Path $bin 'libc++.dll'); Dst = (Join-Path $engineMods 'libc++.whl') },
        @{ Src = (Join-Path $bin 'libunwind.dll'); Dst = (Join-Path $engineMods 'libunwind.whl') },
        @{ Src = (Join-Path $bin 'windhawk-mod-shim.dll'); Dst = (Join-Path $engineMods 'windhawk-mod-shim.dll') }
    )
    foreach ($l in $libs) {
        if (Test-Path $l.Src) {
            try { Copy-Item $l.Src $l.Dst -Force -ErrorAction Stop }
            catch { Log ("Runtime-Lib bereits vorhanden/in Benutzung: " + (Split-Path -Leaf $l.Dst)) }
        }
    }

    # ---- 3. download + compile + install each mod ----
    $profilePath = Join-Path $appData 'userprofile.json'
    $profile = $null
    try { $profile = Get-Content $profilePath -Raw -Encoding UTF8 | ConvertFrom-Json } catch { $profile = $null }
    $tmpDir = Join-Path $env:TEMP 'ado_windhawk'
    New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
    $okCount = 0

    foreach ($m in $cfg.mods) {
        $id = $m.id
        try {
            $srcFile = Join-Path $tmpDir ($id + '.wh.cpp')
            Log ("Lade Quelle: " + $id)
            Invoke-WebRequest -Uri $m.source_url -OutFile $srcFile -UseBasicParsing -TimeoutSec 60
            $text = Get-Content -Path $srcFile -Raw -Encoding UTF8

            $meta = @{ include = @(); exclude = @(); architecture = @() }
            $mb = [regex]::Match($text, '(?s)// ==WindhawkMod==\s*\r?\n(.*?)// ==/WindhawkMod==')
            if ($mb.Success) {
                foreach ($line in ($mb.Groups[1].Value -split "`r?`n")) {
                    $mm = [regex]::Match($line.Trim(), '^//\s*@([A-Za-z_]+)(:[a-zA-Z\-]+)?\s+(.*)$')
                    if ($mm.Success) {
                        $k = $mm.Groups[1].Value; $v = $mm.Groups[3].Value.Trim()
                        if ($k -eq 'include' -or $k -eq 'exclude' -or $k -eq 'architecture') { $meta[$k] += $v }
                        else { $meta[$k] = $v }
                    }
                }
            }
            $version = [string]$meta['version']
            if (-not $version) { $version = '1.0.0' }
            $rnd = Get-Random -Minimum 100000 -Maximum 999999
            $dllName = "{0}_{1}_{2}.dll" -f $id, $version, $rnd
            $outDll = Join-Path $tmpDir $dllName
            $extra = @()
            if ($meta['compilerOptions']) { $extra = ([string]$meta['compilerOptions']).Split(' ', [StringSplitOptions]::RemoveEmptyEntries) }

            # WH_MOD_ID / WH_MOD_VERSION are injected via a tiny header to avoid PowerShell native-argument quoting issues
            $hdr = Join-Path $tmpDir ("whid_" + $id + ".h")
            Set-Content -Path $hdr -Encoding ASCII -Value @(
                ('#define WH_MOD_ID L"' + $id + '"'),
                ('#define WH_MOD_VERSION L"' + $version + '"')
            )
            $clangArgs = @(
                '-std=c++23', '-O2', '-shared', '-DUNICODE', '-D_UNICODE',
                '-DWINVER=0x0A00', '-D_WIN32_WINNT=0x0A00', '-D_WIN32_IE=0x0A00', '-DNTDDI_VERSION=0x0A000008',
                '-D__USE_MINGW_ANSI_STDIO=0', '-DWH_MOD',
                '-include', $hdr,
                $engineLib, '-x', 'c++', $srcFile, '-include', 'windhawk_api.h',
                '-target', 'x86_64-w64-mingw32', '-Wl,--export-all-symbols', '-o', $outDll
            ) + $extra
            Log ("Kompiliere " + $id + " v" + $version + " ...")
            $compileOut = & $clang @clangArgs 2>&1 | Out-String
            if ($LASTEXITCODE -ne 0 -or -not (Test-Path $outDll)) {
                Log ("  Kompilieren fehlgeschlagen (" + $id + "): " + $compileOut.Substring(0, [Math]::Min(600, $compileOut.Length)))
                continue
            }
            Copy-Item $outDll (Join-Path $engineMods $dllName) -Force
            Copy-Item $srcFile (Join-Path $sourcesDir ($id + '.wh.cpp')) -Force

            $key = Join-Path $regBase $id
            Remove-Item $key -Recurse -Force -ErrorAction SilentlyContinue
            New-Item -Path $key -Force | Out-Null
            New-ItemProperty -Path $key -Name LibraryFileName -Value $dllName -PropertyType String -Force | Out-Null
            New-ItemProperty -Path $key -Name Version -Value $version -PropertyType String -Force | Out-Null
            $incList = @($meta['include'])
            if ($m.include) { $incList = @($m.include) }
            $excList = @($meta['exclude'])
            if ($m.exclude) { $excList = @($m.exclude) }
            New-ItemProperty -Path $key -Name Architecture -Value (($meta['architecture'] -join '|')) -PropertyType String -Force | Out-Null
            New-ItemProperty -Path $key -Name Include -Value (($incList -join '|')) -PropertyType String -Force | Out-Null
            New-ItemProperty -Path $key -Name Exclude -Value (($excList -join '|')) -PropertyType String -Force | Out-Null
            New-ItemProperty -Path $key -Name Disabled -Value 0 -PropertyType DWord -Force | Out-Null
            New-ItemProperty -Path $key -Name LoggingEnabled -Value 0 -PropertyType DWord -Force | Out-Null
            New-ItemProperty -Path $key -Name SettingsChangeTime -Value ([int][double]::Parse((Get-Date -UFormat %s))) -PropertyType DWord -Force | Out-Null

            $sk = Join-Path $key 'Settings'
            New-Item -Path $sk -Force | Out-Null
            New-ItemProperty -Path $sk -Name theme -Value ([string]$m.theme) -PropertyType String -Force | Out-Null
            $consts = @($m.constants)
            for ($i = 0; $i -lt $consts.Count; $i++) {
                New-ItemProperty -Path $sk -Name ("styleConstants[{0}]" -f $i) -Value ([string]$consts[$i]) -PropertyType String -Force | Out-Null
            }
            if ($m.controlStyles) {
                $ctrl = @($m.controlStyles)
                for ($ci = 0; $ci -lt $ctrl.Count; $ci++) {
                    $cs = $ctrl[$ci]
                    if (-not $cs -or -not $cs.target) { continue }
                    New-ItemProperty -Path $sk -Name ("controlStyles[{0}].target" -f $ci) -Value ([string]$cs.target) -PropertyType String -Force | Out-Null
                    $st = @($cs.styles)
                    for ($si = 0; $si -lt $st.Count; $si++) {
                        New-ItemProperty -Path $sk -Name ("controlStyles[{0}].styles[{1}]" -f $ci, $si) -Value ([string]$st[$si]) -PropertyType String -Force | Out-Null
                    }
                }
            }
            if ($m.extra) {
                foreach ($ex in @($m.extra)) {
                    if (-not $ex -or -not $ex.name) { continue }
                    if ([string]$ex.type -eq 'dword') {
                        New-ItemProperty -Path $sk -Name ([string]$ex.name) -Value ([int]$ex.value) -PropertyType DWord -Force | Out-Null
                    } else {
                        New-ItemProperty -Path $sk -Name ([string]$ex.name) -Value ([string]$ex.value) -PropertyType String -Force | Out-Null
                    }
                }
            }
            if ($profile) {
                if (-not $profile.mods) { $profile | Add-Member -NotePropertyName mods -NotePropertyValue ([pscustomobject]@{}) -Force }
                $entry = [pscustomobject]@{ version = $version; latestVersion = $version; disabled = $false }
                $profile.mods | Add-Member -NotePropertyName $id -NotePropertyValue $entry -Force
            }
            $okCount++
            Log ("  installiert: " + $id + " v" + $version + " -> " + $dllName)
        } catch {
            Log ("  Fehler bei " + $id + ": " + $_.Exception.Message)
        }
    }
    if ($profile) {
        try { $profile | ConvertTo-Json -Depth 8 | Set-Content -Path $profilePath -Encoding UTF8 } catch { }
    }

    Log ("Mods installiert: " + $okCount + " / " + @($cfg.mods).Count)
    try { Restart-Service -Name Windhawk -Force -ErrorAction Stop; Log 'Windhawk-Dienst neu gestartet.' } catch { Log ("Dienst-Neustart: " + $_.Exception.Message) }
    Start-Sleep -Seconds 3
    try {
        Get-Process explorer -ErrorAction SilentlyContinue | Stop-Process -Force
        Start-Sleep -Seconds 4
        if (-not (Get-Process explorer -ErrorAction SilentlyContinue)) { Start-Process explorer.exe }
        Log 'Explorer neu gestartet.'
    } catch { Log ("Explorer-Neustart: " + $_.Exception.Message) }
    if ($okCount -gt 0) { "$marker OK" | Add-Content -Path $LogPath -Encoding UTF8 } else { "$marker FAILED" | Add-Content -Path $LogPath -Encoding UTF8 }
} catch {
    Log ("Unerwarteter Fehler: " + $_.Exception.Message)
    "$marker FAILED" | Add-Content -Path $LogPath -Encoding UTF8
}
