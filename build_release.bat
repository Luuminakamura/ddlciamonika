@echo off
cd /d "%~dp0"
python -B build_release.py
exit /b %errorlevel%
