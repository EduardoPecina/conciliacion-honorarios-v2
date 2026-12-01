@echo off
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
python -B portal/abrir_validador.py
