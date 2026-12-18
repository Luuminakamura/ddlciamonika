@echo off
cd /d "%~dp0"
python -B bridge/setup_api.py
if errorlevel 1 pause
