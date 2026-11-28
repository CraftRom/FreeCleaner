param(
  [Parameter(Mandatory=$true)][string]$ExePath,
  [Parameter(Mandatory=$true)][ValidateSet('win32','win64')][string]$Arch,
  [Parameter(Mandatory=$true)][string]$Version,
  [string]$OutputDir = 'dist'
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $ExePath -PathType Leaf)) {
  throw "Executable not found: $ExePath"
}

$isccPath = (Get-Command ISCC.exe -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1).Path
if (-not $isccPath) {
  $candidatePaths = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
  )
  foreach ($candidate in $candidatePaths) {
    if ($candidate -and (Test-Path -LiteralPath $candidate -PathType Leaf)) {
      $isccPath = $candidate
      break
    }
  }
}

if (-not $isccPath) {
  throw "Inno Setup compiler not found. Install Inno Setup 6 and ensure ISCC.exe is available."
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$fullExePath = (Resolve-Path -LiteralPath $ExePath).Path
$sourceDir = Split-Path -Parent $fullExePath
$fullOutputDir = (Resolve-Path -LiteralPath $OutputDir).Path

if (-not (Test-Path -LiteralPath (Join-Path $sourceDir 'FreeCleaner.exe') -PathType Leaf)) {
  throw "FreeCleaner.exe was not found inside the package directory: $sourceDir"
}

& $isccPath `
  "/DMySourceDir=$sourceDir" `
  "/DMyAppArch=$Arch" `
  "/DMyAppVersion=$Version" `
  "/DMyOutputDir=$fullOutputDir" `
  (Join-Path $PSScriptRoot "..\installer.iss")

if ($LASTEXITCODE -ne 0) {
  throw "Inno Setup failed with exit code $LASTEXITCODE"
}
