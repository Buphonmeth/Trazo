# Quita la marca de Internet (MOTW) de los archivos de dist.
# Es lo que hace que SmartScreen trate un ejecutable local como descargado.
$ErrorActionPreference = "Stop"
$dist = Join-Path $PSScriptRoot "..\dist"
if (-not (Test-Path $dist)) { throw "No existe $dist" }
Get-ChildItem $dist -File | ForEach-Object {
    Unblock-File -LiteralPath $_.FullName
    Write-Host "desbloqueado: $($_.Name)"
}
