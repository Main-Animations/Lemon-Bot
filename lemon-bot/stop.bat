@echo off
taskkill /F /IM python.exe /T >nul 2>&1
del "%~dp0.bot_marker" >nul 2>&1
