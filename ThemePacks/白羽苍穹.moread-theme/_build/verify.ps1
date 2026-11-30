# 在真实墨阅实例里导入本主题包，读回变量并截图。
# 用法：powershell -NoProfile -ExecutionPolicy Bypass -File verify.ps1
$ErrorActionPreference = "Continue"

$here = $PSScriptRoot
$packDir = Split-Path $here -Parent
$packsRoot = Split-Path $packDir -Parent
$repo = Split-Path $packsRoot -Parent
$appDir = if ($env:MOREAD_APP_DIR) { $env:MOREAD_APP_DIR } else { Join-Path (Split-Path $repo -Parent) "mdreader-pro" }

$electron = Join-Path $appDir "node_modules\electron\dist\electron.exe"
$cdp = Join-Path $appDir "scripts\cdp-eval.js"
$zip = Join-Path $packsRoot "白羽苍穹.moread-theme.zip"
$outDir = Join-Path $here "verify"
$userData = Join-Path $repo "tmp\theme-verify-baiyu"
$port = 9411
$nodeExe = (Get-Command node -ErrorAction SilentlyContinue).Source
if (-not $nodeExe) { $nodeExe = "C:\Users\alp0_\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe" }

foreach ($path in @($electron, $cdp, $zip)) {
  if (-not (Test-Path $path)) { throw "缺少 $path" }
}

New-Item -ItemType Directory -Force -Path $outDir | Out-Null
if (Test-Path $userData) { Remove-Item -Recurse -Force $userData }

function Get-PageTarget {
  param([int]$Port)
  for ($i = 0; $i -lt 90; $i++) {
    Start-Sleep -Milliseconds 350
    try {
      $targets = Invoke-RestMethod "http://127.0.0.1:$Port/json"
      $page = $targets | Where-Object { $_.type -eq "page" } | Select-Object -First 1
      if ($page -and $page.webSocketDebuggerUrl) { return $page.webSocketDebuggerUrl }
    } catch { continue }
  }
  return $null
}

Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
$arguments = @($appDir, "--user-data-dir=$userData", "--remote-debugging-port=$port", "--import-theme=$zip")
$process = Start-Process -FilePath $electron -ArgumentList $arguments -PassThru
$ws = Get-PageTarget -Port $port
if (-not $ws) {
  Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
  throw "CDP 没有起来，无法验证"
}

Start-Sleep -Milliseconds 1800
& $nodeExe $cdp $ws eval "(() => { const button = document.querySelector('#confirmActions .btn-primary'); if (!button) return 'no-dialog'; button.click(); return 'clicked'; })()"
Start-Sleep -Milliseconds 2000

$probe = @'
JSON.stringify({
  themeName: (document.querySelector('#themePackName') || {}).value || null,
  hasHome: !!document.querySelector('.custom-home'),
  homeImage: !!document.querySelector('.custom-home img'),
  homeImageSrc: (document.querySelector('.custom-home img') || {}).getAttribute ? document.querySelector('.custom-home img').getAttribute('src').slice(0, 40) : null,
  accent: getComputedStyle(document.documentElement).getPropertyValue('--accent').trim(),
  paper: getComputedStyle(document.documentElement).getPropertyValue('--paper').trim(),
  ink: getComputedStyle(document.documentElement).getPropertyValue('--ink').trim(),
  sidebar: getComputedStyle(document.documentElement).getPropertyValue('--sidebar').trim(),
  mode: document.documentElement.dataset.theme,
  customCss: !!document.getElementById('appCustomCss'),
  icon: (document.querySelector('.brand-mark img') || {}).src ? document.querySelector('.brand-mark img').src.slice(0, 30) : null,
  stickers: document.querySelectorAll('#stickerLayer .sticker').length,
  buttons: [...document.querySelectorAll('.custom-dock-button')].map((b) => b.title)
})
'@
$state = (& $nodeExe $cdp $ws eval $probe) -join " "
Write-Host $state

& $nodeExe $cdp $ws shot (Join-Path $outDir "reading.png") | Out-Null

# 关掉启动时自动打开的指南标签，回到欢迎页再截一张
for ($i = 0; $i -lt 4; $i++) {
  & $nodeExe $cdp $ws key "w" "KeyW" 2 87 | Out-Null
  Start-Sleep -Milliseconds 450
}
Start-Sleep -Milliseconds 900
$welcome = @'
JSON.stringify({
  hasHome: !!document.querySelector('.custom-home'),
  stickers: document.querySelectorAll('#stickerLayer .sticker').length,
  stickerSrc: (document.querySelector('#stickerLayer .sticker img') || {}).src ? 'data-url' : null,
  paper: getComputedStyle(document.documentElement).getPropertyValue('--paper').trim(),
  surface: getComputedStyle(document.documentElement).getPropertyValue('--surface').trim(),
  dockButtons: [...document.querySelectorAll('.custom-dock-button')].map((b) => b.title)
})
'@
$welcomeState = (& $nodeExe $cdp $ws eval $welcome) -join " "
Write-Host $welcomeState
& $nodeExe $cdp $ws shot (Join-Path $outDir "welcome.png") | Out-Null

[System.IO.File]::WriteAllText((Join-Path $outDir "verify.json"), $state, (New-Object System.Text.UTF8Encoding($false)))
Stop-Process -Id $process.Id -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 1200
Write-Host "done"
