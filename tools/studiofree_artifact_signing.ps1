# Inno SignTool hook for Microsoft Artifact Signing. With no target, validates
# the local configuration and returns the publisher policy to the build script.
param(
    [Parameter(Mandatory = $true)][string]$Config,
    [string]$Target = ''
)
$ErrorActionPreference = 'Stop'
$configPath = (Resolve-Path -LiteralPath $Config).Path
$configRoot = Split-Path -LiteralPath $configPath
$settings = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json

function Resolve-SigningPath([string]$Path, [string]$PathType = 'Leaf') {
    if ([string]::IsNullOrWhiteSpace($Path)) { throw 'A signing configuration file path is missing.' }
    if (-not [IO.Path]::IsPathRooted($Path)) { $Path = Join-Path $configRoot $Path }
    if (-not (Test-Path -LiteralPath $Path -PathType $PathType)) { throw "Signing path is missing: $Path" }
    (Resolve-Path -LiteralPath $Path).Path
}

$signTool = Resolve-SigningPath $settings.sign_tool
$dlib = Resolve-SigningPath $settings.dlib
$metadata = Resolve-SigningPath $settings.metadata
$identity = Get-Content -LiteralPath $metadata -Raw -Encoding UTF8 | ConvertFrom-Json
if ($identity.Endpoint -notmatch '^https://[a-z0-9]+\.codesigning\.azure\.net/?$' -or
    [string]::IsNullOrWhiteSpace($identity.CodeSigningAccountName) -or
    [string]::IsNullOrWhiteSpace($identity.CertificateProfileName)) {
    throw 'Artifact Signing metadata requires a Microsoft regional endpoint, account, and certificate profile.'
}
if ([string]::IsNullOrWhiteSpace($settings.publisher_subject) -or
    $settings.profile_eku -notmatch '^1\.3\.6\.1\.4\.1\.311\.97\.(?!1\.)([0-9]+\.)+[0-9]+$') {
    throw 'Set the expected publisher subject and specific Public Trust profile EKU before signing.'
}

$azureCliBin = $null
if ($settings.azure_cli_bin -or $settings.azure_config_dir) {
    $azureCliBin = Resolve-SigningPath $settings.azure_cli_bin 'Container'
    $azureConfigDir = Resolve-SigningPath $settings.azure_config_dir 'Container'
    if (-not (Test-Path -LiteralPath (Join-Path $azureCliBin 'az.cmd') -PathType Leaf)) {
        throw 'The configured Azure CLI bin directory does not contain az.cmd.'
    }
}

if (-not $Target) {
    [pscustomobject]@{
        publisher_subject = [string]$settings.publisher_subject
        profile_eku = [string]$settings.profile_eku
    }
    return
}

$targetPath = (Resolve-Path -LiteralPath $Target).Path
if ($azureCliBin) {
    $env:Path = "$azureCliBin;$env:Path"
    $env:AZURE_CONFIG_DIR = $azureConfigDir
    $env:AZURE_CORE_ENABLE_BROKER_ON_WINDOWS = 'false'
}
& $signTool sign /fd SHA256 /tr 'http://timestamp.acs.microsoft.com' /td SHA256 /dlib $dlib /dmdf $metadata $targetPath
if ($LASTEXITCODE -ne 0) { throw "Artifact Signing failed for $(Split-Path -Leaf $targetPath)." }
& $signTool verify /pa /all /tw /v $targetPath
if ($LASTEXITCODE -ne 0) { throw "SignTool trust or timestamp verification failed for $(Split-Path -Leaf $targetPath)." }
& (Join-Path $PSScriptRoot 'verify_studiofree_publisher.ps1') -Target $targetPath `
    -ExpectedSubject $settings.publisher_subject -ExpectedProfileEku $settings.profile_eku
