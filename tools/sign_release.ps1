param(
    [Parameter(Mandatory = $true)][string]$Pfx,
    [string]$Password = "",
    [string]$Timestamp = "http://timestamp.digicert.com",
    [string]$Exe = ""
)
$ErrorActionPreference = "Stop"
$exe = if ($Exe) {
    (Resolve-Path $Exe).Path
} else {
    Join-Path $PSScriptRoot "..\dist\AvatarTrainingSuite.exe"
}
if (-not (Test-Path $exe)) {
    throw "No existe $exe. Compila primero con tools\build_win.py --app."
}
$cert = if ($Password) {
    $secure = ConvertTo-SecureString $Password -AsPlainText -Force
    $imported = Import-PfxCertificate -FilePath $Pfx -Password $secure `
        -CertStoreLocation Cert:\CurrentUser\My
    Get-Item "Cert:\CurrentUser\My\$($imported.Thumbprint)"
} else {
    Get-PfxCertificate -FilePath $Pfx
}
if (-not $cert) { throw "No se pudo abrir el certificado $Pfx" }
Write-Host "Firmando con $($cert.Subject) ..."
$sigArgs = @{
    FilePath = $exe
    Certificate = $cert
    HashAlgorithm = "SHA256"
}
if ($Timestamp) { $sigArgs.TimestampServer = $Timestamp }
$sig = Set-AuthenticodeSignature @sigArgs
if ($sig.Status -ne "Valid") {
    throw "La firma no quedó válida: $($sig.StatusMessage)"
}
Write-Host "Firma válida: $($sig.SignerCertificate.Subject)"
Get-AuthenticodeSignature $exe |
    Select-Object Status, StatusMessage, SignerCertificate |
    Format-List
