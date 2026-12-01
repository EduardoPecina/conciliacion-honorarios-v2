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
"%PYTHON%" -B "%~dp0instalar_acceso.py"
if errorlevel 1 goto :error
echo Abre Validador de Honorarios desde el escritorio.
pause
exit /b 0

:error
echo.
echo La instalacion no se completo. Revisa el mensaje anterior.
pause
exit /b 1
