# OBS Recording Notification - one-click installer
#
# What it does:
#   1. Copies the script and the embedded Python 3.6.8 into %APPDATA%\obs-recording-notification
#   2. Points OBS at that Python (obs-studio\user.ini, [Python] Path64bit)
#   3. Adds the script to your active scene collection (Tools > Scripts), backing up every file it edits
#
# Run it through install.bat (double-click). OBS must be closed while this runs.

param(
    [string]$ObsStudioDir = (Join-Path $env:APPDATA 'obs-studio'),
    [string]$InstallDir,
    [switch]$SkipOBSCheck
)

$ErrorActionPreference = 'Stop'
$source    = Split-Path -Parent $MyInvocation.MyCommand.Path
$defaultInstallDir = Join-Path $env:APPDATA 'obs-recording-notification'
$stamp     = Get-Date -Format 'yyyyMMdd-HHmmss'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

function Write-Step($msg) { Write-Host "`n==> $msg" -ForegroundColor Cyan }
function Write-Ok($msg)   { Write-Host "    OK: $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "    WARNING: $msg" -ForegroundColor Yellow }

try {
    Write-Host 'OBS Recording Notification installer' -ForegroundColor White

    # ---- 0. Checks -------------------------------------------------------
    if (-not $SkipOBSCheck -and (Get-Process -Name obs64 -ErrorAction SilentlyContinue)) {
        throw 'OBS Studio is running. Close OBS completely (check the tray), then run the installer again.'
    }
    $userIni = Join-Path $ObsStudioDir 'user.ini'
    $scenesDir = Join-Path $ObsStudioDir 'basic\scenes'
    $pySource = Join-Path $source 'python-3.6.8-embed-amd64'
    $scriptSource = Join-Path $source 'obs_recording_notification.py'
    if (-not (Test-Path $pySource) -or -not (Test-Path $scriptSource)) {
        throw "Installer files are missing next to install.ps1 (expected python-3.6.8-embed-amd64 and obs_recording_notification.py)."
    }

    # ---- 1. Choose install folder ---------------------------------------
    if (-not $InstallDir) {
        Write-Host "`nWhere should the script and Python be installed?"
        $answer = Read-Host "Install folder (press Enter for $defaultInstallDir)"
        $answer = $answer.Trim().Trim('"')
        $InstallDir = if ($answer) { $answer } else { $defaultInstallDir }
    }
    $InstallDir = [IO.Path]::GetFullPath([Environment]::ExpandEnvironmentVariables($InstallDir))
    Write-Host "    Using: $InstallDir"

    # ---- 2. Copy files ---------------------------------------------------
    Write-Step 'Copying script and embedded Python'
    New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null
    $pyTarget = Join-Path $InstallDir 'python-3.6.8-embed-amd64'
    if (Test-Path $pyTarget) { Remove-Item -Recurse -Force $pyTarget }
    Copy-Item -Recurse -Force $pySource $pyTarget
    $scriptTarget = Join-Path $InstallDir 'obs_recording_notification.py'
    Copy-Item -Force $scriptSource $scriptTarget
    Write-Ok "Files installed to $InstallDir"

    # ---- 3. Point OBS at the embedded Python -----------------------------
    Write-Step 'Setting the Python path in OBS'
    if (-not (Test-Path $ObsStudioDir)) { New-Item -ItemType Directory -Force -Path $ObsStudioDir | Out-Null }
    $pyPathForward = $pyTarget -replace '\\', '/'
    $pyLine = "Path64bit=$pyPathForward"

    if (Test-Path $userIni) {
        Copy-Item $userIni "$userIni.pre-install-$stamp.bak"
        $ini = [IO.File]::ReadAllText($userIni)
        if ($ini -match '(?m)^\[Python\]\s*$') {
            if ($ini -match '(?m)^Path64bit=') {
                $ini = [regex]::Replace($ini, '(?m)^Path64bit=.*$', $pyLine)
            } else {
                $ini = [regex]::Replace($ini, '(?m)^\[Python\]\s*$', "[Python]`r`n$pyLine")
            }
        } else {
            $ini = $ini.TrimEnd() + "`r`n`r`n[Python]`r`n$pyLine`r`n"
        }
    } else {
        $ini = "[Python]`r`n$pyLine`r`n"
    }
    [IO.File]::WriteAllText($userIni, $ini, (New-Object System.Text.UTF8Encoding($true)))
    Write-Ok "Python path set to $pyPathForward"

    # ---- 4. Add the script to the active scene collection ----------------
    Write-Step 'Adding the script to your active scene collection'
    $collectionFile = $null
    if (Test-Path $userIni) {
        $m = [regex]::Match([IO.File]::ReadAllText($userIni), '(?m)^SceneCollectionFile=(.+?)\s*$')
        if ($m.Success) { $collectionFile = $m.Groups[1].Value }
    }
    $collectionPath = if ($collectionFile) { Join-Path $scenesDir $collectionFile } else { $null }

    if (-not $collectionPath -or -not (Test-Path $collectionPath)) {
        Write-Warn 'Could not find your active scene collection. The script is installed, but you need to add it once in OBS: Tools > Scripts > + > select obs_recording_notification.py'
    } else {
        Copy-Item $collectionPath "$collectionPath.pre-install-$stamp.bak"
        $json = [IO.File]::ReadAllText($collectionPath)
        $scriptJsonPath = $scriptTarget -replace '\\', '/'
        $scriptJsonPath = $scriptJsonPath.Replace('\', '\\').Replace('"', '\"')
        $entry = "{ `"path`": `"$scriptJsonPath`", `"settings`": {} }"

        if ($json -match '"path":\s*"[^"]*obs_recording_notification\.py"') {
            $json = [regex]::Replace($json, '"path":\s*"[^"]*obs_recording_notification\.py"', "`"path`": `"$scriptJsonPath`"")
            $how = 'updated the existing entry'
        } elseif ($json -match '"scripts-tool":\s*\[\s*\]') {
            $json = [regex]::Replace($json, '"scripts-tool":\s*\[\s*\]', "`"scripts-tool`": [ $entry ]")
            $how = 'added the script'
        } elseif ($json -match '"scripts-tool":\s*\[') {
            $json = [regex]::Replace($json, '"scripts-tool":\s*\[', "`"scripts-tool`": [ $entry, ")
            $how = 'added the script'
        } else {
            $how = $null
        }

        if ($how) {
            [IO.File]::WriteAllText($collectionPath, $json, $utf8NoBom)
            # Sanity check: the edited file must still be valid JSON
            $null = Get-Content -Raw $collectionPath | ConvertFrom-Json
            Write-Ok "$how in '$collectionFile' (backup saved next to it)"
        } else {
            Write-Warn "'$collectionFile' has no scripts list. Add the script once in OBS: Tools > Scripts > + > select obs_recording_notification.py"
        }
    }

    Write-Host "`nDone. Start OBS Studio: the notification script loads automatically." -ForegroundColor Green
    Write-Host 'Check it under Tools > Scripts. Python must show the folder above, and the script should be listed.'
    exit 0
}
catch {
    Write-Host "`nInstall failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
