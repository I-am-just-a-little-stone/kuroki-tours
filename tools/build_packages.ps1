# Build and verify the two delivery archives.
# Run from the project root:
#   powershell -ExecutionPolicy Bypass -File tools/build_packages.ps1

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$deliveryZip = Join-Path $root "Kuroki_Tours_Delivery.zip"
$websiteZip = Join-Path $root "Kuroki_Tours_Website.zip"
$checksums = Join-Path $root "SHA256SUMS.txt"
$staging = Join-Path $env:TEMP ("kuroki-delivery-" + $PID)

Write-Host "Staging in $staging"
if (Test-Path $staging) { Remove-Item -LiteralPath $staging -Recurse -Force }
New-Item -ItemType Directory -Path $staging | Out-Null

# Full delivery: site, Figma bundle, documentation and a pruned tools folder.
Copy-Item -LiteralPath (Join-Path $root "site") -Destination $staging -Recurse
Copy-Item -LiteralPath (Join-Path $root "figma") -Destination $staging -Recurse
Copy-Item -LiteralPath (Join-Path $root "README.md") -Destination $staging
Copy-Item -LiteralPath (Join-Path $root "REPORT.md") -Destination $staging

$toolsOut = Join-Path $staging "tools"
New-Item -ItemType Directory -Path $toolsOut | Out-Null
$excludePrefix = @("_", "figma-fonts.css", "image-candidates.txt", "more-candidates.txt", "wiki-page-images.txt")
$excludeNames = @(
    "debug-index.mjs",
    "find-overflow.mjs",
    "shoot-pricing.mjs",
    "guide-photo-contact.jpg",
    "guide-photo-finalists.jpg"
)
Get-ChildItem -LiteralPath (Join-Path $root "tools") -File | Where-Object {
    $name = $_.Name
    $skip = $false
    foreach ($prefix in $excludePrefix) {
        if ($name -like "$prefix*") { $skip = $true; break }
    }
    if ($excludeNames -contains $name) { $skip = $true }
    if ($name -like "logo-*.png" -or $name -eq "logo-preview.html") { $skip = $true }
    -not $skip
} | Copy-Item -Destination $toolsOut

# Geo data is needed to rebuild the Figma map plate.
Copy-Item -LiteralPath (Join-Path $root "tools\geo") -Destination $toolsOut -Recurse

# Rebuild both archives from scratch.
foreach ($zip in @($deliveryZip, $websiteZip)) {
    if (Test-Path $zip) { Remove-Item -LiteralPath $zip -Force }
}

Write-Host "Compressing website..."
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    (Join-Path $root "site"),
    $websiteZip,
    [System.IO.Compression.CompressionLevel]::Optimal,
    $false
)

Write-Host "Compressing full delivery..."
[System.IO.Compression.ZipFile]::CreateFromDirectory(
    $staging,
    $deliveryZip,
    [System.IO.Compression.CompressionLevel]::Optimal,
    $false
)

function Get-ZipNames($path) {
    $archive = [System.IO.Compression.ZipFile]::OpenRead($path)
    try {
        return @($archive.Entries | ForEach-Object { $_.FullName })
    } finally {
        $archive.Dispose()
    }
}

function Test-ZipEntry($path, $entryName) {
    $archive = [System.IO.Compression.ZipFile]::OpenRead($path)
    try {
        $entry = $archive.GetEntry($entryName)
        return $null -ne $entry -and $entry.Length -gt 0
    } finally {
        $archive.Dispose()
    }
}

function Read-ZipEntryStart($path, $entryName, $count) {
    $archive = [System.IO.Compression.ZipFile]::OpenRead($path)
    try {
        $entry = $archive.GetEntry($entryName)
        if ($null -eq $entry) { throw "Missing entry $entryName in $path" }
        $stream = $entry.Open()
        try {
            $reader = New-Object System.IO.StreamReader($stream)
            $buffer = New-Object char[] $count
            $read = $reader.Read($buffer, 0, $count)
            return -join $buffer[0..($read - 1)]
        } finally {
            $stream.Dispose()
        }
    } finally {
        $archive.Dispose()
    }
}

$websiteNames = Get-ZipNames $websiteZip
$deliveryNames = Get-ZipNames $deliveryZip

$websiteChecks = @(
    "index.html",
    "admin.html",
    "mapa.html",
    "report.html",
    "assets\css\site.css",
    "assets\js\site.js",
    "assets\js\map.js",
    "assets\img\kanto-tokyo-1600.jpg"
)
foreach ($entry in $websiteChecks) {
    if (-not (Test-ZipEntry $websiteZip $entry)) { throw "Website ZIP is missing $entry" }
}

$deliveryChecks = @(
    "site\index.html",
    "site\admin.html",
    "figma\pages\01-home.svg",
    "figma\pages\02-destinations.svg",
    "figma\pages\03-guide-kyoto.svg",
    "figma\pages\04-map.svg",
    "figma\pages\05-seasonal.svg",
    "figma\pages\06-admin.svg",
    "figma\README.md",
    "figma\fonts\Fraunces-Variable.ttf",
    "README.md",
    "REPORT.md",
    "tools\build_site.py",
    "tools\destinations_data.py"
)
foreach ($entry in $deliveryChecks) {
    if (-not (Test-ZipEntry $deliveryZip $entry)) { throw "Delivery ZIP is missing $entry" }
}

$start = Read-ZipEntryStart $websiteZip "index.html" 40
if ($start -notmatch "<!doctype html>") { throw "Website ZIP index.html does not look like HTML" }

$websiteSize = (Get-Item $websiteZip).Length
$deliverySize = (Get-Item $deliveryZip).Length
if ($websiteSize -lt 1000000) { throw "Website ZIP is suspiciously small" }
if ($deliverySize -lt 1000000) { throw "Delivery ZIP is suspiciously small" }

$hashLines = @(
    ((Get-FileHash -LiteralPath $websiteZip -Algorithm SHA256).Hash.ToLower() + "  Kuroki_Tours_Website.zip"),
    ((Get-FileHash -LiteralPath $deliveryZip -Algorithm SHA256).Hash.ToLower() + "  Kuroki_Tours_Delivery.zip")
)
[System.IO.File]::WriteAllText($checksums, ($hashLines -join "`n") + "`n", (New-Object System.Text.UTF8Encoding($false)))

Remove-Item -LiteralPath $staging -Recurse -Force

Write-Host ""
Write-Host "Website ZIP:  $websiteZip"
Write-Host "  entries:    $($websiteNames.Count)"
Write-Host "  size:       $([math]::Round($websiteSize / 1MB, 1)) MB"
Write-Host "Delivery ZIP: $deliveryZip"
Write-Host "  entries:    $($deliveryNames.Count)"
Write-Host "  size:       $([math]::Round($deliverySize / 1MB, 1)) MB"
Write-Host "Checksums:    $checksums"
Get-Content -LiteralPath $checksums
