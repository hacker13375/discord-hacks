@echo off
REM ============================================================
REM  Build PC-Tweaker.exe   (run this ON WINDOWS)
REM  Requires Python 3.8+  (https://python.org - tick "Add to PATH")
REM ============================================================
setlocal

echo Installing PyInstaller (if needed)...
python -m pip install --upgrade pyinstaller || goto :err

echo.
echo Building PC-Tweaker.exe ...
REM  --onefile      single portable .exe
REM  --noconsole    no black console window (GUI only)
REM  --uac-admin    embeds a manifest that requests admin on launch
python -m PyInstaller --onefile --noconsole --uac-admin ^
    --name "PC-Tweaker" ^
    --collect-submodules tkinter ^
    pc_tweaker.py || goto :err

echo.
echo ============================================================
echo  Done!  Your app is here:
echo     %cd%\dist\PC-Tweaker.exe
echo ============================================================
echo  Note: tweaks.py is bundled automatically because pc_tweaker
echo  imports it. Just ship the single dist\PC-Tweaker.exe.
pause
exit /b 0

:err
echo.
echo BUILD FAILED. Make sure Python is installed and on your PATH.
pause
exit /b 1
