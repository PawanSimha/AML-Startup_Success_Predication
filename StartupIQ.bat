@echo off
title StartupIQ - Backend and Frontend
echo =============================================
echo  StartupIQ - Starting backend and frontend
echo =============================================

echo.
echo [1/2] Starting backend on http://localhost:5001 ...
start "StartupIQ Backend" /B cmd /c ".venv\Scripts\python.exe -m uvicorn src.api.app:app --host 0.0.0.0 --port 5001"

echo [2/2] Starting frontend on http://localhost:5000 ...
start "StartupIQ Frontend" /B cmd /c "cd startup-iq && set PORT=5000 && npm run dev"

echo.
echo Frontend:  http://localhost:5000
echo Backend:   http://localhost:5001
echo Close this window to stop both servers.
echo.
start "" http://localhost:5000
pause >nul