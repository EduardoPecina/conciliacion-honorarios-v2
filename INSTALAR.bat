@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "CARPETA_LOG=%LOCALAPPDATA%\Validador de Honorarios"
if not exist "%CARPETA_LOG%\" mkdir "%CARPETA_LOG%"
set "REGISTRO=%CARPETA_LOG%\Instalacion.txt"
> "%REGISTRO%" echo Validador de Honorarios - Customer Services
if errorlevel 1 goto :sin_registro
>> "%REGISTRO%" echo Inicio: %DATE% %TIME%
echo Instalando Validador de Honorarios. Espera a que termine.
call :instalar >> "%REGISTRO%" 2>&1
set "RESULTADO=%ERRORLEVEL%"
>> "%REGISTRO%" echo Fin: %DATE% %TIME% - Codigo de salida: %RESULTADO%
if not "%RESULTADO%"=="0" goto :error
"%PYTHON%" -B "%~dp0instalar_acceso.py" --guardar-registro "%REGISTRO%"
if errorlevel 1 echo No se pudo copiar el registro al escritorio. Respaldo: "%REGISTRO%"
echo Instalacion completada. Abre Validador de Honorarios desde el escritorio.
pause
exit /b 0

:instalar
cd /d "%~dp0" || exit /b 1
findstr /b "__version__" "honorarios\__init__.py"
echo Buscando Python...
set "PYTHON="
for /f "delims=" %%I in ('py -3 -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON=%%I"
if not defined PYTHON for /f "delims=" %%I in ('python -c "import sys; print(sys.executable)" 2^>nul') do set "PYTHON=%%I"
if not defined PYTHON (
    echo No se encontro Python 3. Instalalo y vuelve a ejecutar INSTALAR.bat.
    exit /b 1
)
"%PYTHON%" --version
echo Instalando dependencias...
"%PYTHON%" -m pip --no-color install --user -r "%~dp0requirements-customer.txt"
if errorlevel 1 exit /b %ERRORLEVEL%
echo Copiando el programa y creando el acceso directo...
"%PYTHON%" -B "%~dp0instalar_acceso.py"
exit /b %ERRORLEVEL%

:error
if defined PYTHON "%PYTHON%" -B "%~dp0instalar_acceso.py" --guardar-registro "%REGISTRO%" 2>nul
type "%REGISTRO%"
echo.
echo La instalacion no se completo. Comparte este archivo con soporte:
echo "%REGISTRO%"
start "" explorer.exe /select,"%REGISTRO%"
pause
exit /b %RESULTADO%

:sin_registro
echo No se pudo crear "%REGISTRO%". Revisa los permisos de escritura de esa carpeta.
pause
exit /b 1
