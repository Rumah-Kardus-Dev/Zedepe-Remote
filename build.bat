@echo off
cd /d "%~dp0"
set "ENVFILE=.env"
if not exist "%ENVFILE%" set "ENVFILE=.env.example"
if not exist "%ENVFILE%" (echo Build failed: .env.example or .env is required & pause & exit /b 1)
if "%ENVFILE%"==".env" echo Warning: building from .env, so your PIN will be included in the installer
python -m pip install pyinstaller pywin32 aiohttp comtypes pillow pycaw screen-brightness-control pynput zeroconf send2trash av pi-heif sounddevice || goto fail
python -m PyInstaller --noconfirm --clean --name zr --collect-all av --collect-all pi_heif --collect-all _sounddevice_data --icon icon.ico --version-file version_info.txt --hidden-import win32timezone --collect-submodules pynput --collect-submodules zeroconf zr.py || goto fail
set "ISCC="
for %%v in (6 7) do for %%d in ("%ProgramFiles(x86)%" "%ProgramFiles%" "%LocalAppData%\Programs") do if exist "%%~d\Inno Setup %%v\ISCC.exe" set "ISCC=%%~d\Inno Setup %%v\ISCC.exe"
if not defined ISCC (winget install -e --id JRSoftware.InnoSetup & echo Run build.bat again & pause & exit /b)
"%ISCC%" "/DEnvFile=%ENVFILE%" setup.iss || goto fail
echo Done: output\zedepe_remote_v1.4.5.exe
pause
exit /b
:fail
echo Build failed, see the messages above
pause
