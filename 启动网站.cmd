@echo off
setlocal
cd /d "%~dp0"
node "docs\local-preview\start.cjs" --open
if errorlevel 1 pause
