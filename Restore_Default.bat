@echo off
setlocal
chcp 65001 >nul
title Qwen Fan Cursors - Restore
set "SCRIPT_DIR=%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%Restore_Default_Cursors.ps1"
echo.
pause
