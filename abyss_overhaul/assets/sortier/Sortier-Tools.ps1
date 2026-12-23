param([switch]$SelfTest, [string]$Action = '', [string]$Folder = '')

$ErrorActionPreference = 'Stop'
$StateDir = Join-Path $env:LOCALAPPDATA 'SortierTools'
$UndoFile = Join-Path $StateDir 'last_sort.json'
if (-not (Test-Path $StateDir)) { New-Item -ItemType Directory -Path $StateDir -Force | Out-Null }

$TypeMap = @{
    'Bilder'     = @('.jpg','.jpeg','.png','.gif','.bmp','.webp','.svg','.tif','.tiff','.heic','.ico','.psd','.raw','.cr2','.nef')
    'Dokumente'  = @('.pdf','.doc','.docx','.xls','.xlsx','.ppt','.pptx','.txt','.rtf','.odt','.ods','.odp','.md','.csv','.epub','.mobi')
    'Videos'     = @('.mp4','.mkv','.avi','.mov','.wmv','.webm','.flv','.m4v','.mpg','.mpeg','.ts')
    'Audio'      = @('.mp3','.wav','.flac','.ogg','.m4a','.aac','.wma','.opus','.mid','.midi')
    'Archive'    = @('.zip','.rar','.7z','.tar','.gz','.bz2','.xz','.zst','.iso','.cab')
    'Programme'  = @('.exe','.msi','.bat','.cmd','.ps1','.lnk','.reg','.jar','.vbs')
    'Code'       = @('.py','.js','.ts','.json','.xml','.yml','.yaml','.c','.cpp','.h','.hpp','.cs','.java','.html','.css','.sql','.sh','.lua','.rb','.go','.rs')
}

function Get-Category([string]$ext) {
    $e = $ext.ToLowerInvariant()
    foreach ($k in $TypeMap.Keys) { if ($TypeMap[$k] -contains $e) { return $k } }
    return 'Sonstiges'
}

function Get-FreePath([string]$path) {
    if (-not (Test-Path -LiteralPath $path)) { return $path }
    $dir = Split-Path -Parent $path
    $base = [IO.Path]::GetFileNameWithoutExtension($path)
    $ext = [IO.Path]::GetExtension($path)
    for ($i = 2; $i -lt 10000; $i++) {
        $cand = Join-Path $dir ("{0} ({1}){2}" -f $base, $i, $ext)
        if (-not (Test-Path -LiteralPath $cand)) { return $cand }
    }
    throw "Kein freier Name fuer $path"
}

function Move-Safe([string]$src, [string]$dstDir) {
    if (-not (Test-Path -LiteralPath $dstDir)) { New-Item -ItemType Directory -Path $dstDir -Force | Out-Null }
    $dst = Join-Path $dstDir ([IO.Path]::GetFileName($src))
    $dst = Get-FreePath $dst
    Move-Item -LiteralPath $src -Destination $dst
    return $dst
}

function Get-TopFiles([string]$folder) {
    Get-ChildItem -LiteralPath $folder -File -Force |
        Where-Object { $_.Name -ne 'desktop.ini' -and $_.Name -notlike '~$*' }
}

function Invoke-SortByType([string]$folder, [switch]$Execute, [System.Collections.ArrayList]$Log) {
    $moves = @()
    foreach ($f in (Get-TopFiles $folder)) {
        $cat = Get-Category $f.Extension
        $dst = Join-Path (Join-Path $folder $cat) $f.Name
        $moves += [pscustomobject]@{ From = $f.FullName; To = (Get-FreePath (Join-Path (Join-Path $folder $cat) $f.Name)); Category = $cat; Name = $f.Name }
    }
    if ($Execute) {
        foreach ($m in $moves) {
            $to = Move-Safe $m.From (Split-Path -Parent $m.To)
            [void]$Log.Add([pscustomobject]@{ From = $m.From; To = $to })
        }
    }
    return $moves
}

function Invoke-SortByDate([string]$folder, [switch]$Execute, [System.Collections.ArrayList]$Log) {
    $moves = @()
    foreach ($f in (Get-TopFiles $folder)) {
        $sub = $f.LastWriteTime.ToString('yyyy-MM')
        $moves += [pscustomobject]@{ From = $f.FullName; To = (Get-FreePath (Join-Path (Join-Path $folder $sub) $f.Name)); Category = $sub; Name = $f.Name }
    }
    if ($Execute) {
        foreach ($m in $moves) {
            $to = Move-Safe $m.From (Split-Path -Parent $m.To)
            [void]$Log.Add([pscustomobject]@{ From = $m.From; To = $to })
        }
    }
    return $moves
}

function Get-LargeFiles([string]$folder, [int]$top = 20) {
    Get-ChildItem -LiteralPath $folder -File -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.FullName -notmatch '\\_Duplikate\\' } |
        Sort-Object Length -Descending | Select-Object -First $top
}

function Get-Duplicates([string]$folder) {
    $groups = @()
    $files = Get-ChildItem -LiteralPath $folder -File -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $_.Length -gt 0 -and $_.FullName -notmatch '\\_Duplikate\\' }
    foreach ($sizeGroup in ($files | Group-Object Length | Where-Object { $_.Count -gt 1 })) {
        $byHash = @{}
        foreach ($f in $sizeGroup.Group) {
            try { $h = (Get-FileHash -LiteralPath $f.FullName -Algorithm MD5 -ErrorAction Stop).Hash } catch { continue }
            if (-not $byHash.ContainsKey($h)) { $byHash[$h] = @() }
            $byHash[$h] += $f
        }
        foreach ($kv in $byHash.GetEnumerator()) {
            if ($kv.Value.Count -gt 1) {
                $sorted = @($kv.Value | Sort-Object LastWriteTime)
                $groups += [pscustomobject]@{ Keep = $sorted[0].FullName; Duplicates = @($sorted[1..($sorted.Count-1)] | ForEach-Object { $_.FullName }); Size = $sorted[0].Length }
            }
        }
    }
    return $groups
}

function Move-Duplicates([string]$folder, $groups, [System.Collections.ArrayList]$Log) {
    $dupDir = Join-Path $folder '_Duplikate'
    $n = 0
    foreach ($g in $groups) {
        foreach ($d in $g.Duplicates) {
            $to = Move-Safe $d $dupDir
            [void]$Log.Add([pscustomobject]@{ From = $d; To = $to })
            $n++
        }
    }
    return $n
}

function Get-EmptyFolders([string]$folder) {
    $result = @()
    $dirs = Get-ChildItem -LiteralPath $folder -Directory -Recurse -Force -ErrorAction SilentlyContinue | Sort-Object { $_.FullName.Length } -Descending
    foreach ($d in $dirs) {
        $hasFiles = @(Get-ChildItem -LiteralPath $d.FullName -File -Force -ErrorAction SilentlyContinue).Count -gt 0
        $hasDirs = @(Get-ChildItem -LiteralPath $d.FullName -Directory -Force -ErrorAction SilentlyContinue).Count -gt 0
        if (-not $hasFiles -and -not $hasDirs) { $result += $d.FullName }
    }
    return $result
}

function Invoke-Undo([string]$folder) {
    if (-not (Test-Path $UndoFile)) { return @('Keine letzte Sortierung gespeichert.') }
    $data = Get-Content $UndoFile -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($data.Folder -ne $folder) { return @("Letzte Sortierung war in anderem Ordner: $($data.Folder)") }
    $msgs = @()
    for ($i = $data.Items.Count - 1; $i -ge 0; $i--) {
        $it = $data.Items[$i]
        if ((Test-Path -LiteralPath $it.To) -and -not (Test-Path -LiteralPath $it.From)) {
            $parent = Split-Path -Parent $it.From
            if (-not (Test-Path -LiteralPath $parent)) { New-Item -ItemType Directory -Path $parent -Force | Out-Null }
            Move-Item -LiteralPath $it.To -Destination $it.From
            $msgs += "zurueck: $($it.From)"
        }
    }
    Remove-Item -LiteralPath $UndoFile -Force -ErrorAction SilentlyContinue
    return $msgs
}

function Save-UndoLog([string]$folder, [System.Collections.ArrayList]$Log) {
    if ($Log.Count -eq 0) { return }
    @{ Folder = $folder; When = (Get-Date).ToString('s'); Items = @($Log) } | ConvertTo-Json -Depth 5 | Set-Content -Path $UndoFile -Encoding UTF8
}

# ---------------------------------------------------------------- self test
if ($SelfTest) {
    $tmp = Join-Path $env:TEMP ("SortierTest_" + [guid]::NewGuid().ToString('N').Substring(0,6))
    New-Item -ItemType Directory -Path $tmp -Force | Out-Null
    'a' | Set-Content (Join-Path $tmp 'bild.png'); 'x' | Set-Content (Join-Path $tmp 'text.pdf')
    'z' | Set-Content (Join-Path $tmp 'lied.mp3'); 'q' | Set-Content (Join-Path $tmp 'pack.zip')
    'same' | Set-Content (Join-Path $tmp 'd1.txt'); 'same' | Set-Content (Join-Path $tmp 'd2.txt')
    New-Item -ItemType Directory -Path (Join-Path $tmp 'leer') -Force | Out-Null
    $log = New-Object System.Collections.ArrayList
    $p = Invoke-SortByType $tmp -Execute -Log $log
    "SortByType moved: $($p.Count)"
    $dups = Get-Duplicates $tmp
    "Duplicate groups: $($dups.Count)"
    $moved = Move-Duplicates $tmp $dups $log
    "Moved duplicates: $moved"
    "Empty folders: $((Get-EmptyFolders $tmp).Count)"
    Save-UndoLog $tmp $log
    $u = Invoke-Undo $tmp
    "Undo restored: $($u.Count)"
    "Remaining top-level files: $((Get-TopFiles $tmp).Count)"
    Remove-Item -LiteralPath $tmp -Recurse -Force
    return
}

# ---------------------------------------------------------------- CLI mode (context menu / Files integration)
function Invoke-CliAction {
    param([string]$act, [string]$folder)
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing
    [System.Windows.Forms.Application]::EnableVisualStyles()
    try {
        Add-Type -Namespace Native -Name Dwm -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("dwmapi.dll")]
public static extern int DwmSetWindowAttribute(System.IntPtr hwnd, int attr, ref int value, int size);
'@
    } catch {}
    if (-not $folder -or -not (Test-Path -LiteralPath $folder -PathType Container)) {
        [System.Windows.Forms.MessageBox]::Show("Ordner nicht gefunden:`n$folder", 'Sortier-Tools') | Out-Null
        return
    }
    $folder = (Resolve-Path -LiteralPath $folder).Path
    $plan = @(); $groups = @(); $empty = @(); $lines = @(); $title = ''; $confirmText = ''; $okLabel = ''
    $MB = [math]::Round
    switch ($act) {
        'SortByType' {
            $title = 'Nach Dateityp sortieren'
            $plan = @(Invoke-SortByType $folder)
            if ($plan.Count -eq 0) { $lines = @('Keine Dateien zum Sortieren.') }
            else { $lines = @($plan | ForEach-Object { "  {0}  ->  {1}\" -f $_.Name, $_.Category }); $okLabel = 'Verschieben'; $confirmText = "Nicht-Ordner-Dateien werden in Unterordner nach Dateityp verschoben ($($plan.Count) Dateien). Fortfahren?" }
        }
        'SortByDate' {
            $title = 'Nach Datum sortieren (JJJJ-MM)'
            $plan = @(Invoke-SortByDate $folder)
            if ($plan.Count -eq 0) { $lines = @('Keine Dateien zum Sortieren.') }
            else { $lines = @($plan | ForEach-Object { "  {0}  ->  {1}" -f $_.Name, $_.Category }); $okLabel = 'Verschieben'; $confirmText = "Dateien werden nach Aenderungsdatum in JJJJ-MM-Unterordner verschoben ($($plan.Count) Dateien). Fortfahren?" }
        }
        'BigFiles' {
            $title = 'Groesste Dateien (Top 25)'
            $big = @(Get-LargeFiles $folder 25)
            if ($big.Count -eq 0) { $lines = @('Keine Dateien gefunden.') }
            else { $lines = @($big | ForEach-Object { "{0,9:N1} MB  {1}" -f ($_.Length / 1MB), $_.FullName.Substring($folder.Length).TrimStart('\') }) }
        }
        'Duplicates' {
            $title = 'Doppelte Dateien finden'
            $groups = @(Get-Duplicates $folder)
            $totalDup = 0; $bytes = 0
            foreach ($g in $groups) { $totalDup += $g.Duplicates.Count; $bytes += $g.Size * $g.Duplicates.Count }
            if ($totalDup -eq 0) { $lines = @('Keine doppelten Dateien gefunden.') }
            else {
                $lines = @("Duplikat-Gruppen: $($groups.Count)  |  $totalDup Dateien, $($MB.Invoke($bytes / 1MB, 1)) MB doppelt")
                foreach ($g in $groups) {
                    $lines += ("  BEHALTEN: " + $g.Keep.Substring($folder.Length).TrimStart('\'))
                    foreach ($d in $g.Duplicates) { $lines += ("      DOPPELT: " + $d.Substring($folder.Length).TrimStart('\')) }
                }
                $okLabel = 'In _Duplikate verschieben'
                $confirmText = "$totalDup doppelte Dateien ($($MB.Invoke($bytes / 1MB, 1)) MB) in den Unterordner '_Duplikate' verschieben?`nDie jeweils aelteste Datei bleibt erhalten."
            }
        }
        'EmptyFolders' {
            $title = 'Leere Ordner entfernen'
            $empty = @(Get-EmptyFolders $folder)
            if ($empty.Count -eq 0) { $lines = @('Keine leeren Ordner gefunden.') }
            else { $lines = @($empty | ForEach-Object { "  " + $_.Substring($folder.Length).TrimStart('\') }); $okLabel = 'Entfernen'; $confirmText = "$($empty.Count) leere Ordner endgueltig loeschen?" }
        }
        'Undo' {
            $title = 'Letzte Sortierung rueckgaengig'
            $res = @(Invoke-Undo $folder)
            $lines = @($res | ForEach-Object { "  $_" })
            if ($lines.Count -eq 0) { $lines = @('Nichts rueckgaengig gemacht.') }
        }
        default {
            [System.Windows.Forms.MessageBox]::Show("Unbekannte Aktion: $act", 'Sortier-Tools') | Out-Null
            return
        }
    }

    $bg = [System.Drawing.Color]::FromArgb(18, 14, 63)
    $panel = [System.Drawing.Color]::FromArgb(27, 22, 82)
    $pink = [System.Drawing.Color]::FromArgb(255, 91, 208)
    $cyan = [System.Drawing.Color]::FromArgb(53, 224, 255)
    $txt = [System.Drawing.Color]::FromArgb(236, 232, 255)
    $muted = [System.Drawing.Color]::FromArgb(169, 163, 230)

    $form = New-Object System.Windows.Forms.Form
    $form.Text = "Sortier-Tools - $title"
    $form.Size = New-Object System.Drawing.Size(860, 560)
    $form.StartPosition = 'CenterScreen'
    $form.BackColor = $bg; $form.ForeColor = $txt
    $form.Font = New-Object System.Drawing.Font('Segoe UI Variable', 10)
    $form.TopMost = $true

    $lblTitle = New-Object System.Windows.Forms.Label
    $lblTitle.Text = $title; $lblTitle.Font = New-Object System.Drawing.Font('Segoe UI Variable Display', 16, [System.Drawing.FontStyle]::Bold)
    $lblTitle.ForeColor = $pink; $lblTitle.AutoSize = $true; $lblTitle.Location = New-Object System.Drawing.Point(18, 12)
    $form.Controls.Add($lblTitle)

    $lblDir = New-Object System.Windows.Forms.Label
    $lblDir.Text = $folder; $lblDir.ForeColor = $cyan; $lblDir.AutoSize = $true; $lblDir.Location = New-Object System.Drawing.Point(20, 48)
    $form.Controls.Add($lblDir)

    $list = New-Object System.Windows.Forms.ListBox
    $list.Location = New-Object System.Drawing.Point(18, 78); $list.Size = New-Object System.Drawing.Size(806, 386)
    $list.BackColor = [System.Drawing.Color]::FromArgb(10, 8, 40); $list.ForeColor = $cyan
    $list.BorderStyle = 'FixedSingle'; $list.Font = New-Object System.Drawing.Font('Cascadia Mono', 9.5)
    $list.HorizontalScrollbar = $true
    foreach ($l in $lines) { [void]$list.Items.Add($l) }
    $form.Controls.Add($list)

    $status = New-Object System.Windows.Forms.Label
    $status.Text = ''; $status.ForeColor = $muted; $status.AutoSize = $true; $status.Location = New-Object System.Drawing.Point(20, 478)
    $form.Controls.Add($status)

    $btnClose = New-Object System.Windows.Forms.Button
    $btnClose.Text = 'Schliessen'; $btnClose.Size = New-Object System.Drawing.Size(140, 38); $btnClose.Location = New-Object System.Drawing.Point(684, 472)
    $btnClose.FlatStyle = 'Flat'; $btnClose.BackColor = $panel; $btnClose.ForeColor = $txt
    $btnClose.FlatAppearance.BorderColor = [System.Drawing.Color]::FromArgb(90, 78, 170); $btnClose.DialogResult = 'Cancel'
    $form.Controls.Add($btnClose)

    $btnOk = $null
    if ($confirmText) {
        $btnOk = New-Object System.Windows.Forms.Button
        $btnOk.Text = $okLabel; $btnOk.Size = New-Object System.Drawing.Size(250, 38); $btnOk.Location = New-Object System.Drawing.Point(420, 472)
        $btnOk.FlatStyle = 'Flat'; $btnOk.BackColor = $pink; $btnOk.ForeColor = [System.Drawing.Color]::FromArgb(26, 10, 40)
        $btnOk.FlatAppearance.BorderColor = $pink
        $btnOk.Font = New-Object System.Drawing.Font('Segoe UI Variable', 10, [System.Drawing.FontStyle]::Bold)
        $form.Controls.Add($btnOk)
    }
    $form.AcceptButton = $btnOk; $form.CancelButton = $btnClose

    $script:CliCtx = @{ Act = $act; Folder = $folder; Groups = $groups; Empty = $empty; List = $list; Status = $status; BtnOk = $btnOk; Confirm = $confirmText }
    if ($btnOk) {
        $btnOk.Add_Click({
            $ctx = $script:CliCtx
            if (-not $ctx.Confirm) { return }
            if ([System.Windows.Forms.MessageBox]::Show($ctx.Confirm, 'Sortier-Tools', [System.Windows.Forms.MessageBoxButtons]::YesNo, [System.Windows.Forms.MessageBoxIcon]::Question) -ne 'Yes') { return }
            switch ($ctx.Act) {
                'SortByType' { $log = New-Object System.Collections.ArrayList; $done = @(Invoke-SortByType $ctx.Folder -Execute -Log $log); Save-UndoLog $ctx.Folder $log; $ctx.Status.Text = "Erledigt: $($done.Count) Dateien nach Dateityp sortiert. Undo moeglich." }
                'SortByDate' { $log = New-Object System.Collections.ArrayList; $done = @(Invoke-SortByDate $ctx.Folder -Execute -Log $log); Save-UndoLog $ctx.Folder $log; $ctx.Status.Text = "Erledigt: $($done.Count) Dateien nach Datum sortiert. Undo moeglich." }
                'Duplicates' { $log = New-Object System.Collections.ArrayList; $n = Move-Duplicates $ctx.Folder $ctx.Groups $log; Save-UndoLog $ctx.Folder $log; $ctx.Status.Text = "Erledigt: $n Duplikate nach '_Duplikate' verschoben. Undo moeglich." }
                'EmptyFolders' { $n = 0; foreach ($e in $ctx.Empty) { Remove-Item -LiteralPath $e -Force -ErrorAction SilentlyContinue; $n++ }; $ctx.Status.Text = "Erledigt: $n leere Ordner entfernt." }
            }
            $ctx.List.Items.Clear(); [void]$ctx.List.Items.Add($ctx.Status.Text); $ctx.BtnOk.Enabled = $false; $ctx.Confirm = ''
        })
    }
    $form.Add_Shown({
        try {
            $dark = 1; [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 20, [ref]$dark, 4) | Out-Null
            $caption = 0x003F0E12; [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 35, [ref]$caption, 4) | Out-Null
            $border = 0x00D05BFF; [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 34, [ref]$border, 4) | Out-Null
        } catch {}
    })
    [void]$form.ShowDialog()
    $form.Dispose()
}

if ($Action) { Invoke-CliAction -act $Action -folder $Folder; return }

# ---------------------------------------------------------------- GUI
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()
try {
    Add-Type -Namespace Native -Name Dwm -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("dwmapi.dll")]
public static extern int DwmSetWindowAttribute(System.IntPtr hwnd, int attr, ref int value, int size);
'@
} catch {}

$bg = [System.Drawing.Color]::FromArgb(18, 14, 63)
$panel = [System.Drawing.Color]::FromArgb(27, 22, 82)
$pink = [System.Drawing.Color]::FromArgb(255, 91, 208)
$cyan = [System.Drawing.Color]::FromArgb(53, 224, 255)
$txt = [System.Drawing.Color]::FromArgb(236, 232, 255)
$muted = [System.Drawing.Color]::FromArgb(169, 163, 230)
$font = New-Object System.Drawing.Font('Segoe UI Variable', 10)
$fontBold = New-Object System.Drawing.Font('Segoe UI Variable', 11, [System.Drawing.FontStyle]::Bold)
$fontTitle = New-Object System.Drawing.Font('Segoe UI Variable Display', 20, [System.Drawing.FontStyle]::Bold)

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Sortier-Tools'
$form.Size = New-Object System.Drawing.Size(940, 640)
$form.StartPosition = 'CenterScreen'
$form.BackColor = $bg
$form.ForeColor = $txt
$form.Font = $font
$form.MinimumSize = New-Object System.Drawing.Size(820, 560)

$title = New-Object System.Windows.Forms.Label
$title.Text = 'Sortier-Tools'
$title.Font = $fontTitle
$title.ForeColor = $pink
$title.AutoSize = $true
$title.Location = New-Object System.Drawing.Point(24, 14)
$form.Controls.Add($title)

$sub = New-Object System.Windows.Forms.Label
$sub.Text = 'Ordner aufraeumen, grosse & doppelte Dateien finden, alles mit Vorschau und Undo.'
$sub.ForeColor = $cyan
$sub.AutoSize = $true
$sub.Location = New-Object System.Drawing.Point(28, 56)
$form.Controls.Add($sub)

$lblFolder = New-Object System.Windows.Forms.Label
$lblFolder.Text = 'Ordner:'
$lblFolder.AutoSize = $true
$lblFolder.Location = New-Object System.Drawing.Point(28, 96)
$form.Controls.Add($lblFolder)

$tbFolder = New-Object System.Windows.Forms.TextBox
$tbFolder.Location = New-Object System.Drawing.Point(92, 92)
$tbFolder.Size = New-Object System.Drawing.Size(600, 28)
$tbFolder.BackColor = $panel
$tbFolder.ForeColor = $txt
$tbFolder.BorderStyle = 'FixedSingle'
$form.Controls.Add($tbFolder)

function New-Btn([string]$text, [int]$x, [int]$y, [int]$w, [int]$h, [bool]$primary = $false) {
    $b = New-Object System.Windows.Forms.Button
    $b.Text = $text; $b.Location = New-Object System.Drawing.Point($x, $y); $b.Size = New-Object System.Drawing.Size($w, $h)
    $b.FlatStyle = 'Flat'; $b.FlatAppearance.BorderSize = 1
    if ($primary) { $b.BackColor = $pink; $b.ForeColor = [System.Drawing.Color]::FromArgb(26, 10, 40); $b.FlatAppearance.BorderColor = $pink; $b.Font = $fontBold }
    else { $b.BackColor = $panel; $b.ForeColor = $txt; $b.FlatAppearance.BorderColor = [System.Drawing.Color]::FromArgb(90, 78, 170); $b.FlatAppearance.MouseOverBackColor = [System.Drawing.Color]::FromArgb(55, 40, 140) }
    $b.Cursor = [System.Windows.Forms.Cursors]::Hand
    return $b
}

$btnBrowse = New-Btn 'Ordner waehlen...' 700 90 130 30 $true
$btnBrowse.Add_Click({
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = 'Ordner zum Sortieren waehlen'
    if ($tbFolder.Text -and (Test-Path -LiteralPath $tbFolder.Text)) { $dlg.SelectedPath = $tbFolder.Text }
    if ($dlg.ShowDialog() -eq 'OK') { $tbFolder.Text = $dlg.SelectedPath }
})
$form.Controls.Add($btnBrowse)

$list = New-Object System.Windows.Forms.ListBox
$list.Location = New-Object System.Drawing.Point(300, 140)
$list.Size = New-Object System.Drawing.Size(610, 420)
$list.BackColor = [System.Drawing.Color]::FromArgb(10, 8, 40)
$list.ForeColor = $cyan
$list.BorderStyle = 'FixedSingle'
$list.Font = New-Object System.Drawing.Font('Cascadia Mono', 9.5)
$list.HorizontalScrollbar = $true
$form.Controls.Add($list)

$status = New-Object System.Windows.Forms.Label
$status.Text = 'Bereit.'
$status.AutoSize = $true
$status.ForeColor = $muted
$status.Location = New-Object System.Drawing.Point(28, 574)
$form.Controls.Add($status)

function Get-Folder {
    $f = $tbFolder.Text.Trim()
    if (-not $f -or -not (Test-Path -LiteralPath $f -PathType Container)) {
        [System.Windows.Forms.MessageBox]::Show('Bitte zuerst einen gueltigen Ordner waehlen.', 'Sortier-Tools') | Out-Null
        return $null
    }
    return (Resolve-Path -LiteralPath $f).Path
}

function Confirm([string]$msg) {
    return ([System.Windows.Forms.MessageBox]::Show($msg, 'Sortier-Tools', [System.Windows.Forms.MessageBoxButtons]::YesNo, [System.Windows.Forms.MessageBoxIcon]::Question) -eq 'Yes')
}

$y = 140; $w = 250; $h = 42; $gap = 10
$btnType = New-Btn '1  Nach Dateityp sortieren' 28 $y $w $h $true; $y += $h + $gap
$btnDate = New-Btn '2  Nach Datum sortieren (JJJJ-MM)' 28 $y $w $h $true; $y += $h + $gap
$btnBig  = New-Btn '3  Groesste Dateien anzeigen' 28 $y $w $h $false; $y += $h + $gap
$btnDup  = New-Btn '4  Doppelte Dateien finden' 28 $y $w $h $false; $y += $h + $gap
$btnEmpty= New-Btn '5  Leere Ordner entfernen' 28 $y $w $h $false; $y += $h + $gap + 8
$btnUndo = New-Btn 'Undo  letzte Sortierung' 28 $y $w $h $false
$form.Controls.AddRange(@($btnType, $btnDate, $btnBig, $btnDup, $btnEmpty, $btnUndo))

$btnType.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $plan = Invoke-SortByType $f
    $list.Items.Clear(); $list.Items.Add("Vorschau: $($plan.Count) Dateien in $f") | Out-Null
    foreach ($m in $plan) { $list.Items.Add(("  {0}  ->  {1}\" -f $m.Name, $m.Category)) | Out-Null }
    if ($plan.Count -eq 0) { $status.Text = 'Keine Dateien zum Sortieren.'; return }
    if (Confirm "Nicht-Ordner-Dateien werden in Unterordner nach Dateityp verschoben.`nAktuell ($($plan.Count)) Dateien. Fortfahren?") {
        $log = New-Object System.Collections.ArrayList
        $done = Invoke-SortByType $f -Execute -Log $log
        Save-UndoLog $f $log
        $list.Items.Clear(); $list.Items.Add("Erledigt: $($done.Count) Dateien verschoben. Undo moeglich.") | Out-Null
        $status.Text = "Sortiert nach Dateityp: $($done.Count) Dateien."
    }
})
$btnDate.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $plan = Invoke-SortByDate $f
    $list.Items.Clear(); $list.Items.Add("Vorschau: $($plan.Count) Dateien in $f") | Out-Null
    foreach ($m in $plan) { $list.Items.Add(("  {0}  ->  {1}" -f $m.Name, $m.Category)) | Out-Null }
    if ($plan.Count -eq 0) { $status.Text = 'Keine Dateien zum Sortieren.'; return }
    if (Confirm "Dateien werden nach Aenderungsdatum in JJJJ-MM-Unterordner verschoben.`nAktuell ($($plan.Count)) Dateien. Fortfahren?") {
        $log = New-Object System.Collections.ArrayList
        $done = Invoke-SortByDate $f -Execute -Log $log
        Save-UndoLog $f $log
        $list.Items.Clear(); $list.Items.Add("Erledigt: $($done.Count) Dateien verschoben. Undo moeglich.") | Out-Null
        $status.Text = "Sortiert nach Datum: $($done.Count) Dateien."
    }
})
$btnBig.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $big = Get-LargeFiles $f 25
    $list.Items.Clear(); $list.Items.Add("Top 25 groesste Dateien in $f") | Out-Null
    foreach ($b in $big) { $list.Items.Add(("{0,9:N1} MB  {1}" -f ($b.Length / 1MB), $b.FullName.Substring($f.Length).TrimStart('\'))) | Out-Null }
    $status.Text = "$($big.Count) grosse Dateien gefunden."
})
$btnDup.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $status.Text = 'Suche Duplikate (Hash-Vergleich)...'; [System.Windows.Forms.Application]::DoEvents()
    $groups = Get-Duplicates $f
    $list.Items.Clear(); $list.Items.Add("Duplikat-Gruppen: $($groups.Count)") | Out-Null
    $totalDup = 0; $bytes = 0
    foreach ($g in $groups) {
        $totalDup += $g.Duplicates.Count; $bytes += $g.Size * $g.Duplicates.Count
        $list.Items.Add(("  BEHALTEN: {0}" -f $g.Keep.Substring($f.Length).TrimStart('\'))) | Out-Null
        foreach ($d in $g.Duplicates) { $list.Items.Add(("      DOPPELT: {0}" -f $d.Substring($f.Length).TrimStart('\'))) | Out-Null }
    }
    $status.Text = "$totalDup Duplikate, $([math]::Round($bytes/1MB,1)) MB doppelt."
    if ($totalDup -gt 0 -and (Confirm "$totalDup doppelte Dateien ($([math]::Round($bytes/1MB,1)) MB) in den Unterordner '_Duplikate' verschieben?`nDie jeweils aelteste Datei bleibt erhalten.")) {
        $log = New-Object System.Collections.ArrayList
        $n = Move-Duplicates $f $groups $log
        Save-UndoLog $f $log
        $list.Items.Clear(); $list.Items.Add("Erledigt: $n Duplikate nach '_Duplikate' verschoben. Undo moeglich.") | Out-Null
        $status.Text = "$n Duplikate verschoben."
    }
})
$btnEmpty.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $empty = Get-EmptyFolders $f
    $list.Items.Clear(); $list.Items.Add("Leere Ordner: $($empty.Count)") | Out-Null
    foreach ($e in $empty) { $list.Items.Add("  $($e.Substring($f.Length).TrimStart('\'))") | Out-Null }
    if ($empty.Count -gt 0 -and (Confirm "$($empty.Count) leere Ordner endgueltig loeschen?")) {
        foreach ($e in $empty) { Remove-Item -LiteralPath $e -Force -ErrorAction SilentlyContinue }
        $status.Text = "$($empty.Count) leere Ordner entfernt."
    }
})
$btnUndo.Add_Click({
    $f = Get-Folder; if (-not $f) { return }
    $msgs = Invoke-Undo $f
    $list.Items.Clear(); foreach ($m in $msgs) { $list.Items.Add($m) | Out-Null }
    $status.Text = "Undo: $($msgs.Count) Eintraege."
})

$form.Add_Shown({
    try {
        $dark = 1
        [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 20, [ref]$dark, 4) | Out-Null
        $caption = 0x003F0E12   # COLORREF 0x00BBGGRR -> #120E3F indigo
        [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 35, [ref]$caption, 4) | Out-Null
        $border = 0x00D05BFF    # pink border
        [Native.Dwm]::DwmSetWindowAttribute($form.Handle, 34, [ref]$border, 4) | Out-Null
    } catch {}
})

if ($SelfTest) { return }
[void]$form.ShowDialog()
