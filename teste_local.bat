@echo off
cd /d "%~dp0"
python -B bridge\demo.py
if errorlevel 1 pause
