param(
    [switch]$Help,
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$ExtraArgs
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$Runner = Join-Path $ProjectRoot "tools\generated_tests\run_unity_tests.py"

if ($Help) {
    Write-Host @"
Usage:
  .\scripts\dev\run_unity_tests.ps1 [TEST_RUNNER_ARG...]

Run the generated unit-test helper.

What it does:
  python tools\generated_tests\run_unity_tests.py [TEST_RUNNER_ARG...]

Python resolution order:
  1. .venv\Scripts\python.exe under the repository root
  2. .venv\bin\python under the repository root
  3. py -3
  4. python

Common arguments:
  --regen
      Regenerate generated tests before running them.

  --clean
      Clean stale generated test outputs before regeneration.

  --pytest-args=ARGS
      Pass ARGS through to pytest, for example --pytest-args=-q.

Examples:
  .\scripts\dev\run_unity_tests.ps1
  .\scripts\dev\run_unity_tests.ps1 --regen --clean --pytest-args=-q

Options:
  -Help
      Show this wrapper help and exit.
"@
    exit 0
}

$WindowsVenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
$UnixVenvPython = Join-Path $ProjectRoot ".venv\bin\python"

if (Test-Path -LiteralPath $WindowsVenvPython) {
    & $WindowsVenvPython $Runner @ExtraArgs
    exit $LASTEXITCODE
}

if (Test-Path -LiteralPath $UnixVenvPython) {
    & $UnixVenvPython $Runner @ExtraArgs
    exit $LASTEXITCODE
}

if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $Runner @ExtraArgs
    exit $LASTEXITCODE
}

if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $Runner @ExtraArgs
    exit $LASTEXITCODE
}

throw "Python was not found. Run .\scripts\dev\install_env.ps1 first."
