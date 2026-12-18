@echo off
cd /d "%~dp0"
python -B bridge\server.py
if errorlevel 1 pause
