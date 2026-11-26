[CmdletBinding()]
param([switch]$Replace)

$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot '..\skills\codex-bridge\scripts\bridge.py'
$root = Join-Path $env:LOCALAPPDATA 'CodexBridge'
$target = Join-Path $root 'bridge.py'
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw 'Launcher source not found.' }
$python = Get-Command python -ErrorAction Stop
& $python.Source -B $source --version
if ($LASTEXITCODE -ne 0) { throw 'Python launcher verification failed.' }
$expected = (Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
if (Test-Path -LiteralPath $target) {
    if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Target is not a regular file.' }
    $actual = (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash
    if ($actual -eq $expected) { Write-Output "Already installed: $target"; return }
    if (-not $Replace) { throw 'Different launcher exists. Use -Replace explicitly to back up and replace it.' }
    $backup = Join-Path $root ('bridge.backup.' + [guid]::NewGuid().ToString('N') + '.py')
    Copy-Item -LiteralPath $target -Destination $backup
    Write-Output "Backup: $backup"
}
New-Item -ItemType Directory -Path $root -Force | Out-Null
Copy-Item -LiteralPath $source -Destination $target -Force
if ((Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash -ne $expected) { throw 'Installed launcher hash mismatch.' }
Write-Output "Installed: $target"
Write-Output "SHA256: $expected"
