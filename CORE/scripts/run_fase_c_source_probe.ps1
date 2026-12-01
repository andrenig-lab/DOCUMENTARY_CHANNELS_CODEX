[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$DeliveryZip,
    [Parameter(Mandatory = $true)][string]$PreflightZip,
    [Parameter(Mandatory = $true)][string]$ExecutionCoreZip,
    [Parameter(Mandatory = $true)][string]$Workspace
)

$ErrorActionPreference = "Stop"

if (-not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
    throw "FFprobe was not found on PATH. Install/use the verified FFmpeg toolchain before running this probe."
}

$expected = @{
    Preflight = "cffb07a1865165102ee01dd6c5e4339827d2af8dc17b8ea7ef014d548ff3ede2"
    ExecutionCore = "febfa60a6c9e4b8bcf814ceab8a4842ef0c9f0f038a794cc4a03aac062544bf3"
}

$paths = @{
    Delivery = $DeliveryZip
    Preflight = $PreflightZip
    ExecutionCore = $ExecutionCoreZip
}

foreach ($entry in $paths.GetEnumerator()) {
    if (-not (Test-Path -LiteralPath $entry.Value -PathType Leaf)) {
        throw "$($entry.Key) ZIP not found: $($entry.Value)"
    }
}

foreach ($name in @("Preflight", "ExecutionCore")) {
    $actual = (Get-FileHash -LiteralPath $paths[$name] -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $expected[$name]) {
        throw "$name source ZIP SHA-256 mismatch. Actual: $actual"
    }
}

if (-not (Test-Path -LiteralPath $Workspace -PathType Container)) {
    New-Item -ItemType Directory -Path $Workspace -Force | Out-Null
}
if (Get-ChildItem -LiteralPath $Workspace -Force | Select-Object -First 1) {
    throw "Workspace must be empty: $Workspace"
}

$scriptPath = Join-Path $PSScriptRoot "verify_vox_export_against_fase_c.py"
if (-not (Test-Path -LiteralPath $scriptPath -PathType Leaf)) {
    throw "Probe script not found: $scriptPath"
}

$pythonArgs = @(
    $scriptPath,
    "--delivery-zip", $DeliveryZip,
    "--preflight-zip", $PreflightZip,
    "--execution-core-zip", $ExecutionCoreZip,
    "--workspace", $Workspace
)

& python @pythonArgs
if ($LASTEXITCODE -ne 0) {
    throw "FASE C source probe failed with exit code $LASTEXITCODE"
}

$reportPath = Join-Path $Workspace "probe_report.json"
if (-not (Test-Path -LiteralPath $reportPath -PathType Leaf)) {
    throw "Probe exited successfully but did not write $reportPath"
}

Write-Host "FASE C synthetic source probe completed. Report: $reportPath"
Write-Host "This is pre-render validation only; it is not a render or production approval."
