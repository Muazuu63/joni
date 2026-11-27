@echo off
title JONI - Autonomous AI Web Dashboard
cd /d "%~dp0"
echo ===============================================================
echo     Starting JONI Holographic Web Interface (Localhost)
echo     Web Dashboard: http://localhost:8000
echo ===============================================================
"C:\Users\makhl\AppData\Local\Programs\Python\Python311\python.exe" -m jarvis.web.app
pause
