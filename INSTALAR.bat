@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON="
for /f "delims=" %%I in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON=%%I"
if not defined PYTHON for /f "delims=" %%I in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON=%%I"
if not defined PYTHON (
    echo Instala Python 3 para Windows y vuelve a ejecutar INSTALAR.bat.
    goto :error
)
"%PYTHON%" -m pip install --user -r "%~dp0requirements-customer.txt"
if errorlevel 1 goto :error
set "CUSTOMER_PYTHON=%PYTHON%"
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $desktop=[Environment]::GetFolderPath('DesktopDirectory'); if (-not (Test-Path -LiteralPath $desktop -PathType Container)) { throw 'No se encontro el escritorio.' }; $shell=New-Object -ComObject WScript.Shell; $shortcut=$shell.CreateShortcut((Join-Path $desktop 'Honorarios - Customer Services.lnk')); $shortcut.TargetPath=$env:CUSTOMER_PYTHON; $shortcut.WindowStyle=7; $windowless=Join-Path (Split-Path -Parent $env:CUSTOMER_PYTHON) 'pythonw.exe'; if (Test-Path -LiteralPath $windowless -PathType Leaf) { $shortcut.TargetPath=$windowless; $shortcut.WindowStyle=1 }; $shortcut.Arguments='-B -m streamlit run portal/customer_app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false'; $shortcut.WorkingDirectory=(Get-Location).Path; $shortcut.Description='Validar XML y generar TXT de honorarios'; $shortcut.Save()"
if errorlevel 1 goto :error
echo.
echo Abre Honorarios - Customer Services desde el escritorio.
pause
exit /b 0

:error
echo.
echo La instalacion no se completo. Revisa el mensaje anterior.
pause
exit /b 1
