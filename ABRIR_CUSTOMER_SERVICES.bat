@echo off
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
python -m streamlit run portal/customer_app.py --server.address=127.0.0.1 --browser.gatherUsageStats=false
