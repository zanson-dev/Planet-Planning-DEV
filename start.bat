@echo off
setlocal
echo Starting server...
cd /d "%~dp0"
python -m pip install -r requirements.txt > nul 2>&1
echo Checking for updates...
python run.py
if defined CI goto :eof
echo Server stopped. Press any key to exit...
pause
