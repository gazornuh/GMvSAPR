@echo off
cd /d "%~dp0"
py solar.py --demo
if errorlevel 1 pause
