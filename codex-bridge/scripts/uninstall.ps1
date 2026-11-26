[CmdletBinding(SupportsShouldProcess)]
param()

$ErrorActionPreference = 'Stop'
$source = Join-Path $PSScriptRoot '..\skills\codex-bridge\scripts\bridge.py'
$target = Join-Path (Join-Path $env:LOCALAPPDATA 'CodexBridge') 'bridge.py'
if (-not (Test-Path -LiteralPath $target)) { Write-Output 'Launcher is not installed.'; return }
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw 'Launcher source not found.' }
if (-not (Test-Path -LiteralPath $target -PathType Leaf)) { throw 'Target is not a regular file.' }
if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash) { throw 'Installed launcher differs from this version; not removed.' }
if ($PSCmdlet.ShouldProcess($target, 'Remove launcher only')) {
    Remove-Item -LiteralPath $target
    Write-Output 'Launcher removed. Logs and backups retained.'
}
