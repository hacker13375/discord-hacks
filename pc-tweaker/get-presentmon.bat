@echo off
REM ==================================================================
REM  Download PresentMon (Intel/Microsoft, free & open source) so the
REM  app's FPS Benchmark can measure real in-game FPS.
REM  Saves it as PresentMon.exe next to this script. Run on Windows.
REM ==================================================================
setlocal
cd /d "%~dp0"

echo Fetching the latest PresentMon 1.x (x64) from GitHub...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "try { $h=@{'User-Agent'='pc-tweaker'};" ^
  " $rel=Invoke-RestMethod -Uri 'https://api.github.com/repos/GameTechDev/PresentMon/releases' -Headers $h;" ^
  " $a=$rel | ForEach-Object { $_.assets } | Where-Object { $_.name -match 'PresentMon-1.*x64.*\.exe$' } | Select-Object -First 1;" ^
  " if (-not $a) { Write-Host 'Could not find a PresentMon 1.x x64 asset.'; exit 1 };" ^
  " Invoke-WebRequest -Uri $a.browser_download_url -OutFile 'PresentMon.exe' -Headers $h;" ^
  " Write-Host ('Downloaded ' + $a.name + ' -> PresentMon.exe') }" ^
  "catch { Write-Host $_.Exception.Message; exit 1 }"

if exist "%~dp0PresentMon.exe" (
    echo.
    echo Done:  %~dp0PresentMon.exe
    echo Now open PC-Tweaker, click "Benchmark FPS", and capture.
) else (
    echo.
    echo Failed. Download PresentMon-1.x x64 manually from:
    echo   https://github.com/GameTechDev/PresentMon/releases
    echo and save it next to this script as PresentMon.exe
)
pause
