param(
    [switch]$Help,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ExtraArgs
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$DefaultArgs = @("--host", "127.0.0.1", "--port", "10706", "--reload", "--workers", "20")

if ($Help) {
    Write-Host @"
Usage:
  .\scripts\dev\run_server.ps1 [APP_ARG...]

Start the backend API/WebSocket service for source development.

Default app arguments:
  --host 127.0.0.1
  --port 10706
  --reload
  --workers 20

Python resolution order:
  1. .venv\Scripts\python.exe under the repository root
  2. .venv\bin\python under the repository root
  3. uv run python
  4. py -3
  5. python

Arguments:
  APP_ARG
      Any extra argument is appended to python -m src.app after the defaults.
      Later duplicate CLI options usually override earlier defaults, depending
      on the application parser.

Examples:
  .\scripts\dev\run_server.ps1
  .\scripts\dev\run_server.ps1 --port 18080
  .\scripts\dev\run_server.ps1 --host 127.0.0.1 --workers 4

Options:
  -Help
      Show this help text and exit.
"@
    exit 0
}

Set-Location $ProjectRoot

$WindowsVenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$UnixVenvPython = Join-Path $ProjectRoot ".venv\bin\python"

if (Test-Path -LiteralPath $WindowsVenvPython) {
    & $WindowsVenvPython -m src.app @DefaultArgs @ExtraArgs
    exit $LASTEXITCODE
}

if (Test-Path -LiteralPath $UnixVenvPython) {
    & $UnixVenvPython -m src.app @DefaultArgs @ExtraArgs
    exit $LASTEXITCODE
}

if (Get-Command uv -ErrorAction SilentlyContinue) {
    & uv run python -m src.app @DefaultArgs @ExtraArgs
    exit $LASTEXITCODE
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 -m src.app @DefaultArgs @ExtraArgs
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python -m src.app @DefaultArgs @ExtraArgs
    exit $LASTEXITCODE
}

throw "Python was not found. Run .\scripts\dev\install_env.ps1 first."
