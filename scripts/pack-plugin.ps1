param(
  [Parameter(Mandatory = $true)][string]$PluginDir
)

$ErrorActionPreference = 'Stop'
$dir = (Resolve-Path -LiteralPath $PluginDir).Path
$manifestPath = Join-Path $dir 'plugin.json'
if (-not (Test-Path -LiteralPath $manifestPath)) { throw "plugin.json not found: $manifestPath" }
$manifest = Get-Content -LiteralPath $manifestPath -Raw -Encoding UTF8 | ConvertFrom-Json
if (-not $manifest.id -or -not $manifest.version) { throw 'plugin.json needs id and version' }

$releaseDir = Join-Path $dir 'Release'
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null
$zipPath = Join-Path $releaseDir "$($manifest.id)-$($manifest.version).zip"
if (Test-Path -LiteralPath $zipPath) { Remove-Item -LiteralPath $zipPath -Force }

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [System.IO.Compression.ZipFile]::Open($zipPath, [System.IO.Compression.ZipArchiveMode]::Create)
try {
  $files = Get-ChildItem -LiteralPath $dir -Recurse -File | Where-Object {
    $_.FullName -notlike "*$([IO.Path]::DirectorySeparatorChar)Release$([IO.Path]::DirectorySeparatorChar)*" -and
    -not $_.Name.StartsWith('.')
  }
  foreach ($file in $files) {
    $relative = $file.FullName.Substring($dir.Length + 1).Replace('\', '/')
    [void][System.IO.Compression.ZipFileExtensions]::CreateEntryFromFile(
      $archive, $file.FullName, $relative, [System.IO.Compression.CompressionLevel]::Optimal
    )
  }
} finally {
  $archive.Dispose()
}

Write-Host $zipPath
