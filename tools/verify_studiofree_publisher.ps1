# Shared build and packaging gate. Uses Windows Authenticode policy.
param(
    [Parameter(Mandatory = $true)][string]$Target,
    [string]$ExpectedThumbprint = '',
    [string]$ExpectedSubject = '',
    [string]$ExpectedProfileEku = '',
    [switch]$RequireCommercialInstaller
)
$ErrorActionPreference = 'Stop'
$publicTrustEku = '1.3.6.1.4.1.311.97.1.0'
$codeSigningEku = '1.3.6.1.5.5.7.3.3'
$lifetimeSigningEku = '1.3.6.1.4.1.311.10.3.13'
$artifactProfile = [bool]($ExpectedSubject -or $ExpectedProfileEku)
if ($artifactProfile) {
    if ($ExpectedThumbprint -or [string]::IsNullOrWhiteSpace($ExpectedSubject) -or
        $ExpectedProfileEku -notmatch '^1\.3\.6\.1\.4\.1\.311\.97\.(?!1\.)([0-9]+\.)+[0-9]+$') {
        throw 'Artifact Signing requires an exact publisher subject and a specific Public Trust profile EKU.'
    }
} elseif ($ExpectedThumbprint -notmatch '^[0-9a-fA-F]{40}$') {
    throw 'A customer distribution requires an expected publisher certificate thumbprint.'
}

$signature = Get-AuthenticodeSignature -LiteralPath $Target
$signer = $signature.SignerCertificate
if ($signature.Status -ne 'Valid' -or -not $signer -or $signer.Subject -eq $signer.Issuer) {
    throw 'The executable lacks a trusted Authenticode publisher signature.'
}
if ($RequireCommercialInstaller) {
    $productName = [string](Get-Item -LiteralPath $Target).VersionInfo.ProductName
    if ($signature.SignatureType -ne 'Authenticode' -or $productName.Trim() -cne 'StudioFree MoCap') {
        throw 'Commercial packaging requires an embedded signature and the commercial StudioFree MoCap product identity.'
    }
}
$ekus = @($signer.Extensions | Where-Object { $_.Oid.Value -eq '2.5.29.37' } |
    ForEach-Object { $_.EnhancedKeyUsages } | ForEach-Object { $_.Value })
if ($lifetimeSigningEku -in $ekus) { throw 'Lifetime-only signatures cannot be used for production.' }

if ($artifactProfile) {
    if ($signature.SignatureType -ne 'Authenticode' -or -not $signature.TimeStamperCertificate) {
        throw 'Artifact Signing requires an embedded Authenticode signature with a verified timestamp.'
    }
    if ($signer.Subject -cne $ExpectedSubject -or $ExpectedProfileEku -notin $ekus -or
        $publicTrustEku -notin $ekus -or $codeSigningEku -notin $ekus) {
        throw 'The executable does not match the expected Artifact Signing Public Trust publisher and profile.'
    }
} else {
    if ($ekus -like '1.3.6.1.4.1.311.97.*') {
        throw 'Artifact Signing certificates require profile-based publisher verification.'
    }
    if ($signer.Thumbprint -ne $ExpectedThumbprint) {
        throw 'The executable does not match the expected publisher certificate.'
    }
}
