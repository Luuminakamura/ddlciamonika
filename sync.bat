@echo off
setlocal
set "MAS=C:\Program Files (x86)\Steam\steamapps\common\Doki Doki Literature Club"
set "DEST=%MAS%\game\Submods\ConversaLivre"
if not exist "%MAS%\game\zz_submods.rpyc" (
    echo MAS nao encontrado. Confira o caminho em sync.bat.
    exit /b 1
)
if not exist "%DEST%\" mkdir "%DEST%"
if not exist "%DEST%\" exit /b 1
copy /Y "%~dp0submod\ConversaLivre\texts.json" "%DEST%\texts.json" >nul
if errorlevel 1 exit /b 1
copy /Y "%~dp0submod\ConversaLivre\conversa_livre.rpy" "%DEST%\conversa_livre.rpy" >nul
if errorlevel 1 exit /b 1
if not exist "%DEST%\ui" mkdir "%DEST%\ui"
copy /Y "%~dp0submod\ConversaLivre\ui\*.png" "%DEST%\ui\" >nul
if errorlevel 1 exit /b 1
echo Conversa Livre instalado em "%DEST%".
