@echo off
cd /d "%~dp0bridge"
ConversaLivre.exe --demo pt-BR
if errorlevel 1 pause
