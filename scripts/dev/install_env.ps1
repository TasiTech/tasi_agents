param(
    [switch]$Help
)

$ErrorActionPreference = "Stop"

if ($Help) {
    Write-Host @"
Usage:
  .\scripts\dev\install_env.ps1

Install the source runtime environment:
  - create or reuse .venv
  - install backend Python dependencies from requirements.txt
  - install frontend dependencies under src/webui

Options:
  -Help
      Show this help text and exit.

Details:
  Python
      The script uses Python 3.12 through the Windows py launcher when available,
      then validates python and common install paths. If no working Python 3.12
      is found, it installs Python 3.12 with winget.
      It creates .venv under the repository root when .venv does not exist.

  Backend dependencies
      Installed with .venv\Scripts\python.exe -m pip install -r requirements.txt.

  Frontend dependencies
      Installed with npm install --prefix src\webui.

  MinerU on Windows
      requirements.txt skips MinerU on Windows to keep the main pip pass stable.
      The script installs MinerU separately with uv and retries once with the
      Aliyun PyPI mirror when the default index cannot resolve MinerU.

Requirements:
  - Python 3.12
  - Node.js LTS with npm

Examples:
  .\scripts\dev\install_env.ps1
"@
    exit 0
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$VenvDir = Join-Path $ProjectRoot ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$Python312Check = "import sys; raise SystemExit(0 if sys.version_info[:2] == (3, 12) else 1)"

function Invoke-NativeCommand {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [string[]]$Arguments = @()
    )

    & $FilePath @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "Command failed with exit code ${LASTEXITCODE}: $FilePath $($Arguments -join ' ')"
    }
}

function Test-Python312 {
    param(
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [string[]]$PrefixArgs = @()
    )

    if (!(Test-Path -LiteralPath $FilePath -PathType Leaf) -and !(Get-Command $FilePath -ErrorAction SilentlyContinue)) {
        return $false
    }

    try {
        & $FilePath @PrefixArgs @("-c", $Python312Check) *> $null
        return $LASTEXITCODE -eq 0
    }
    catch {
        return $false
    }
}

function Get-Python312 {
    $PyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($PyLauncher -and (Test-Python312 $PyLauncher.Source @("-3.12"))) {
        return @{ FilePath = $PyLauncher.Source; Arguments = @("-3.12") }
    }

    foreach ($CommandName in @("python3.12", "python3", "python")) {
        $Command = Get-Command $CommandName -ErrorAction SilentlyContinue
        if ($Command -and (Test-Python312 $Command.Source)) {
            return @{ FilePath = $Command.Source; Arguments = @() }
        }
    }

    $CandidatePaths = @()
    if ($env:LOCALAPPDATA) {
        $CandidatePaths += Join-Path $env:LOCALAPPDATA "Programs\Python\Python312\python.exe"
        $CandidatePaths += Join-Path $env:LOCALAPPDATA "Microsoft\WindowsApps\python3.12.exe"
    }
    if ($env:ProgramFiles) {
        $CandidatePaths += Join-Path $env:ProgramFiles "Python312\python.exe"
    }
    if (${env:ProgramFiles(x86)}) {
        $CandidatePaths += Join-Path ${env:ProgramFiles(x86)} "Python312\python.exe"
    }

    foreach ($Candidate in $CandidatePaths) {
        if ($Candidate -and (Test-Python312 $Candidate)) {
            return @{ FilePath = $Candidate; Arguments = @() }
        }
    }

    return $null
}

function Install-Python312 {
    $Winget = Get-Command winget -ErrorAction SilentlyContinue
    if (!$Winget) {
        throw "Python 3.12 was not found, and winget is unavailable. Install Python 3.12, then rerun this script."
    }

    Write-Host "==> Installing Python 3.12 with winget"
    Invoke-NativeCommand $Winget.Source @(
        "install",
        "--id", "Python.Python.3.12",
        "--exact",
        "--force",
        "--source", "winget",
        "--scope", "user",
        "--accept-package-agreements",
        "--accept-source-agreements"
    ) | Out-Host

    $Python312 = Get-Python312
    if (!$Python312) {
        throw "Python 3.12 was installed but was not found. Open a new terminal or repair the Python launcher, then rerun this script."
    }
    return $Python312
}

function Refresh-ProcessPath {
    $PathParts = @(
        [Environment]::GetEnvironmentVariable("Path", "Machine"),
        [Environment]::GetEnvironmentVariable("Path", "User"),
        [Environment]::GetEnvironmentVariable("Path", "Process")
    ) | Where-Object { $_ }
    $env:Path = ($PathParts -join ";")
}

function Get-FirstExistingFile {
    param(
        [string[]]$Paths
    )

    foreach ($Path in $Paths) {
        if ($Path -and (Test-Path -LiteralPath $Path -PathType Leaf)) {
            return $Path
        }
    }
    return $null
}

function Get-Npm {
    $Npm = Get-Command npm -ErrorAction SilentlyContinue
    if ($Npm) {
        return $Npm.Source
    }

    Refresh-ProcessPath
    $Npm = Get-Command npm -ErrorAction SilentlyContinue
    if ($Npm) {
        return $Npm.Source
    }

    $CandidatePaths = @()
    if ($env:ProgramFiles) {
        $CandidatePaths += Join-Path $env:ProgramFiles "nodejs\npm.cmd"
    }
    if (${env:ProgramFiles(x86)}) {
        $CandidatePaths += Join-Path ${env:ProgramFiles(x86)} "nodejs\npm.cmd"
    }
    if ($env:APPDATA) {
        $CandidatePaths += Join-Path $env:APPDATA "npm\npm.cmd"
    }
    if ($env:LOCALAPPDATA) {
        $CandidatePaths += Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Links\npm.cmd"
        $WinGetPackages = Join-Path $env:LOCALAPPDATA "Microsoft\WinGet\Packages"
        if (Test-Path -LiteralPath $WinGetPackages -PathType Container) {
            $WingetNpm = Get-ChildItem -LiteralPath $WinGetPackages -Recurse -Filter npm.cmd -ErrorAction SilentlyContinue |
                Where-Object { $_.FullName -match "OpenJS\.NodeJS\.LTS|node-v" } |
                Select-Object -First 1
            if ($WingetNpm) {
                $CandidatePaths += $WingetNpm.FullName
            }
        }
    }

    return Get-FirstExistingFile $CandidatePaths
}

function Install-NodeLts {
    $Winget = Get-Command winget -ErrorAction SilentlyContinue
    if (!$Winget) {
        throw "npm was not found, and winget is unavailable. Install Node.js LTS, then rerun this script."
    }

    Write-Host "==> Installing Node.js LTS with winget"
    Invoke-NativeCommand $Winget.Source @(
        "install",
        "--id", "OpenJS.NodeJS.LTS",
        "--exact",
        "--force",
        "--source", "winget",
        "--scope", "user",
        "--accept-package-agreements",
        "--accept-source-agreements"
    ) | Out-Host
}

function Resolve-Npm {
    $NpmPath = Get-Npm
    if (!$NpmPath) {
        Install-NodeLts
        Refresh-ProcessPath
        $NpmPath = Get-Npm
    }
    if (!$NpmPath) {
        throw "Node.js LTS was installed but npm was not found. Open a new terminal, then rerun this script."
    }
    return $NpmPath
}

function Resolve-VenvUv {
    $UvPath = Join-Path $VenvDir "Scripts\uv.exe"
    if (Test-Path -LiteralPath $UvPath -PathType Leaf) {
        return $UvPath
    }

    Write-Host "==> Installing uv for MinerU installation"
    Invoke-NativeCommand $VenvPython @("-m", "pip", "install", "--upgrade", "uv") | Out-Host
    if (Test-Path -LiteralPath $UvPath -PathType Leaf) {
        return $UvPath
    }

    $Uv = Get-Command uv -ErrorAction SilentlyContinue
    if ($Uv) {
        return $Uv.Source
    }

    throw "uv was installed but uv.exe was not found. Open a new terminal, then rerun this script."
}

function Install-MinerU {
    Write-Host "==> Installing MinerU for Windows"
    $Uv = [string]((Resolve-VenvUv | Select-Object -Last 1))
    $InstallArgs = @("pip", "install", "--python", $VenvPython, "-U", "mineru[core]>=3.4.0,<4")
    try {
        Invoke-NativeCommand $Uv $InstallArgs
    }
    catch {
        Write-Host "==> Retrying MinerU install with Aliyun PyPI mirror"
        try {
            Invoke-NativeCommand $Uv (@("pip", "install", "--python", $VenvPython, "--index-url", "https://mirrors.aliyun.com/pypi/simple", "-U", "mineru[core]>=3.4.0,<4"))
        }
        catch {
            throw "Failed to install MinerU on Windows. Check network/Python compatibility, or use the Docker MinerU service. Last error: $_"
        }
    }

    $MineruExe = Join-Path $VenvDir "Scripts\mineru.exe"
    if (!(Test-Path -LiteralPath $MineruExe -PathType Leaf)) {
        throw "MinerU installation finished, but mineru.exe was not found in .venv\Scripts."
    }
}

function New-Venv {
    $Python312 = Get-Python312
    if (!$Python312) {
        $Python312 = Install-Python312
    }

    Invoke-NativeCommand $Python312["FilePath"] (@($Python312["Arguments"]) + @("-m", "venv", $VenvDir))
}

if (!(Test-Path -LiteralPath $VenvPython)) {
    Write-Host "==> Creating Python 3.12 virtual environment"
    New-Venv
}

if (!(Test-Path -LiteralPath $VenvPython)) {
    throw "Virtual environment Python was not found after creating .venv."
}

& $VenvPython -c $Python312Check
if ($LASTEXITCODE -ne 0) {
    throw ".venv must use Python 3.12. Remove .venv and rerun this script."
}

Write-Host "==> Installing backend dependencies"
Invoke-NativeCommand $VenvPython @("-m", "pip", "install", "--upgrade", "pip")
Invoke-NativeCommand $VenvPython @("-m", "pip", "install", "-r", (Join-Path $ProjectRoot "requirements.txt"))

Install-MinerU

$Npm = Resolve-Npm

Write-Host "==> Installing frontend dependencies"
Invoke-NativeCommand $Npm @("install", "--prefix", (Join-Path $ProjectRoot "src\webui"))

Write-Host ""
Write-Host "Source environment installed."
Write-Host "Backend: .\scripts\dev\run_server.sh or .venv\Scripts\python.exe -m src.app --host 127.0.0.1 --port 10706 --reload --workers 20"
Write-Host "WebUI:   .\scripts\dev\run_webui.sh or npm --prefix src\webui run dev"
