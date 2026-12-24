param(
  [string]$InputPdf = "resource\skills\design\frontend\theme-factory\theme-showcase.pdf",
  [string]$ServerUrl = "http://223.87.244.65:15555/v1",
  [string]$ModelName = "PaddleOCR-VL-0.9B",
  [string]$SavePath = ".tmp_paddleocr_cli_test\output",
  [string]$PaddleOcrCommand = ".venv\Scripts\paddleocr.exe",
  [switch]$SkipModelsCheck
)

$ErrorActionPreference = "Stop"

function Resolve-RepoPath([string]$PathValue) {
  if ([System.IO.Path]::IsPathRooted($PathValue)) {
    return $PathValue
  }
  return Join-Path (Get-Location) $PathValue
}

$resolvedInput = Resolve-RepoPath $InputPdf
$resolvedSavePath = Resolve-RepoPath $SavePath
$runtimeDir = Resolve-RepoPath ".tmp_paddleocr_cli_test"
$cacheDir = Join-Path $runtimeDir ".paddlex_cache"
$homeDir = Join-Path $runtimeDir ".home"

if (-not (Test-Path -LiteralPath $resolvedInput)) {
  throw "Input PDF not found: $resolvedInput"
}

New-Item -ItemType Directory -Force -Path $resolvedSavePath | Out-Null
New-Item -ItemType Directory -Force -Path $cacheDir | Out-Null
New-Item -ItemType Directory -Force -Path $homeDir | Out-Null

$env:PADDLE_PDX_CACHE_HOME = $cacheDir
$env:PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK = "True"
$env:HOME = $homeDir
$env:USERPROFILE = $homeDir
$env:XDG_CACHE_HOME = Join-Path $homeDir ".cache"
$env:PYTHONUNBUFFERED = "1"

Write-Host "PaddleOCR backend smoke test"
Write-Host "Input PDF: $resolvedInput"
Write-Host "Server URL: $ServerUrl"
Write-Host "Model name: $ModelName"
Write-Host "Save path: $resolvedSavePath"
Write-Host ""

if (-not $SkipModelsCheck) {
  Write-Host "Checking $ServerUrl/models ..."
  try {
    $modelsResponse = Invoke-WebRequest -Uri "$ServerUrl/models" -Method Get -TimeoutSec 15
    Write-Host "Models endpoint status: $($modelsResponse.StatusCode)"
    if ($modelsResponse.Content) {
      Write-Host $modelsResponse.Content
    }
  } catch {
    Write-Warning "Models endpoint failed: $($_.Exception.Message)"
  }
  Write-Host ""
}

$paddleArgs = @(
  "doc_parser",
  "--input", $resolvedInput,
  "--vl_rec_backend", "vllm-server",
  "--vl_rec_server_url", $ServerUrl,
  "--vl_rec_model_name", $ModelName,
  "--save_path", $resolvedSavePath,
  "--use_layout_detection", "False",
  "--use_doc_orientation_classify", "False",
  "--use_doc_unwarping", "False",
  "--use_chart_recognition", "False",
  "--use_seal_recognition", "False",
  "--use_ocr_for_image_block", "False"
)

Write-Host "Running:"
Write-Host "$PaddleOcrCommand $($paddleArgs -join ' ')"
Write-Host ""

$elapsed = Measure-Command {
  & $PaddleOcrCommand @paddleArgs
  $script:exitCode = $LASTEXITCODE
}

Write-Host ""
Write-Host "Elapsed seconds: $([Math]::Round($elapsed.TotalSeconds, 3))"
Write-Host "Exit code: $exitCode"
Write-Host ""
Write-Host "Output files:"
Get-ChildItem -Path $resolvedSavePath -Recurse -ErrorAction SilentlyContinue |
  Select-Object FullName, Length, LastWriteTime |
  Format-Table -AutoSize

exit $exitCode
