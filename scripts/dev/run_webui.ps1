param(
    [switch]$Help,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ExtraArgs
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$WebuiDir = Join-Path $ProjectRoot "src\webui"
$EnvFile = Join-Path $ProjectRoot ".env"

function Get-DotEnvValue {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    if (!(Test-Path -LiteralPath $Path)) {
        return $null
    }

    foreach ($RawLine in Get-Content -LiteralPath $Path) {
        $Line = $RawLine.Trim()
        if (!$Line) {
            continue
        }
        if ($Line.StartsWith("export ")) {
            $Line = $Line.Substring(7).Trim()
        }
        $AssignmentIndex = $Line.IndexOf("${Name}=")
        if ($AssignmentIndex -lt 0) {
            $AssignmentIndex = $Line.IndexOf("${Name} =")
        }
        if ($AssignmentIndex -lt 0) {
            continue
        }

        $Line = $Line.Substring($AssignmentIndex).Trim()
        $SeparatorIndex = $Line.IndexOf("=")
        if ($SeparatorIndex -lt 1) {
            continue
        }
        $Key = $Line.Substring(0, $SeparatorIndex).Trim()
        if ($Key -ne $Name) {
            continue
        }

        $Value = $Line.Substring($SeparatorIndex + 1).Trim()
        $CommentIndex = $Value.IndexOf(" #")
        if ($CommentIndex -ge 0) {
            $Value = $Value.Substring(0, $CommentIndex).Trim()
        }
        if ($Value.Length -ge 2) {
            $FirstChar = $Value.Substring(0, 1)
            $LastChar = $Value.Substring($Value.Length - 1, 1)
            if (($FirstChar -eq '"' -and $LastChar -eq '"') -or ($FirstChar -eq "'" -and $LastChar -eq "'")) {
                $Value = $Value.Substring(1, $Value.Length - 2)
            }
        }
        return $Value
    }

    return $null
}

function Test-HasPortArg {
    param([string[]]$Args)

    for ($Index = 0; $Index -lt $Args.Count; $Index++) {
        $Arg = $Args[$Index]
        if ($Arg -eq "--port" -or $Arg -like "--port=*") {
            return $true
        }
    }

    return $false
}

if ($Help) {
    Write-Host @"
Usage:
  .\scripts\dev\run_webui.ps1 [NPM_DEV_ARG...]

Start the React/TypeScript WebUI development server.

What it does:
  Read WEBUI_PORT from .env when --port is not provided.
  npm --prefix src\webui run dev -- [--port WEBUI_PORT] [NPM_DEV_ARG...]

Arguments:
  NPM_DEV_ARG
      Extra arguments passed after npm run dev --.
      Use this for Vite flags such as --host, --port, or --strictPort.

Examples:
  .\scripts\dev\run_webui.ps1
  .\scripts\dev\run_webui.ps1 --host 127.0.0.1
  .\scripts\dev\run_webui.ps1 --port 8501

Options:
  -Help
      Show this help text and exit.
"@
    exit 0
}

$Npm = Get-Command npm -ErrorAction SilentlyContinue
if (!$Npm) {
    throw "npm was not found. Install Node.js, then run .\scripts\dev\install_env.ps1."
}

$DefaultArgs = @()
$WebuiPort = Get-DotEnvValue -Path $EnvFile -Name "WEBUI_PORT"
$StartupProfile = Join-Path $ProjectRoot "workspace\.tasi-startup.json"
if (Test-Path -LiteralPath $StartupProfile) {
    $Startup = Get-Content -LiteralPath $StartupProfile -Raw | ConvertFrom-Json
    if ($Startup.WEBUI_PORT -match '^\d{1,5}$' -and [int]$Startup.WEBUI_PORT -ge 1 -and [int]$Startup.WEBUI_PORT -le 65535) {
        $WebuiPort = [string]$Startup.WEBUI_PORT
    }
}
if ($WebuiPort) {
    $env:WEBUI_PORT = $WebuiPort
}
if ($WebuiPort -and !(Test-HasPortArg -Args $ExtraArgs)) {
    $DefaultArgs += @("--port", $WebuiPort)
    Write-Host "Using configured WebUI port: $WebuiPort"
}

$NpmArgs = @("--prefix", $WebuiDir, "run", "dev", "--") + $DefaultArgs + $ExtraArgs
& $Npm.Source @NpmArgs
exit $LASTEXITCODE
