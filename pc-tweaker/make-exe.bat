@echo off
REM ==================================================================
REM  Wrap PC-Tweaker.hta into PC-Tweaker.exe using IExpress,
REM  which is BUILT INTO Windows. No Python, no downloads, no installs.
REM  Just double-click this file on Windows.
REM ==================================================================
setlocal
set "DIR=%~dp0"
set "SED=%DIR%PC-Tweaker.sed"

if not exist "%DIR%PC-Tweaker.hta" (
    echo ERROR: PC-Tweaker.hta not found next to this script.
    pause & exit /b 1
)

echo Generating IExpress config...
> "%SED%" echo [Version]
>> "%SED%" echo Class=IEXPRESS
>> "%SED%" echo SEDVersion=3
>> "%SED%" echo [Options]
>> "%SED%" echo PackagePurpose=InstallApp
>> "%SED%" echo ShowInstallProgramWindow=0
>> "%SED%" echo HideExtractAnimation=1
>> "%SED%" echo UseLongFileName=1
>> "%SED%" echo InsideCompressed=0
>> "%SED%" echo CAB_FixedSize=0
>> "%SED%" echo CAB_ResvCodeSigning=0
>> "%SED%" echo RebootMode=N
>> "%SED%" echo InstallPrompt=%%InstallPrompt%%
>> "%SED%" echo DisplayLicense=%%DisplayLicense%%
>> "%SED%" echo FinishMessage=%%FinishMessage%%
>> "%SED%" echo TargetName=%%TargetName%%
>> "%SED%" echo FriendlyName=%%FriendlyName%%
>> "%SED%" echo AppLaunched=%%AppLaunched%%
>> "%SED%" echo PostInstallCmd=%%PostInstallCmd%%
>> "%SED%" echo AdminQuietInstCmd=%%AdminQuietInstCmd%%
>> "%SED%" echo UserQuietInstCmd=%%UserQuietInstCmd%%
>> "%SED%" echo SourceFiles=SourceFiles
>> "%SED%" echo [Strings]
>> "%SED%" echo InstallPrompt=
>> "%SED%" echo DisplayLicense=
>> "%SED%" echo FinishMessage=
>> "%SED%" echo TargetName=%DIR%PC-Tweaker.exe
>> "%SED%" echo FriendlyName=PC Tweaker
>> "%SED%" echo AppLaunched=mshta.exe PC-Tweaker.hta
>> "%SED%" echo PostInstallCmd=^<None^>
>> "%SED%" echo AdminQuietInstCmd=
>> "%SED%" echo UserQuietInstCmd=
>> "%SED%" echo FILE0="PC-Tweaker.hta"
if exist "%DIR%pc-tweaker.ico" >> "%SED%" echo FILE1="pc-tweaker.ico"
>> "%SED%" echo [SourceFiles]
>> "%SED%" echo SourceFiles0=%DIR%
>> "%SED%" echo [SourceFiles0]
>> "%SED%" echo %%FILE0%%=
if exist "%DIR%pc-tweaker.ico" >> "%SED%" echo %%FILE1%%=

echo Building PC-Tweaker.exe ...
iexpress /N /Q "%SED%"

if exist "%DIR%PC-Tweaker.exe" (
    del "%SED%" >nul 2>&1
    echo.
    echo ==================================================================
    echo  Done!  Your app:  %DIR%PC-Tweaker.exe
    echo  Double-click it like any program. Windows SmartScreen may warn
    echo  the first time because it is unsigned - choose More info ^> Run anyway.
    echo ==================================================================
) else (
    echo.
    echo Build failed. IExpress should exist at C:\Windows\System32\iexpress.exe
)
pause
