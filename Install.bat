@echo off
setlocal
chcp 65001 >nul
title Qwen Fan Cursors - Installer
set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%Install_Qwen_Cursors.ps1"
echo.
pause
