@echo off
title StartupIQ - Backend & Frontend
echo =============================================
echo  StartupIQ - Starting backend and frontend
echo =============================================

echo.
echo [1/2] Starting backend on http://localhost:8000 ...
start "StartupIQ Backend" /B cmd /c ".venv\Scripts\python.exe -m uvicorn src.api.app:app --host 0.0.0.0 --port 8000"

echo [2/2] Starting frontend on http://localhost:3000 ...
start "StartupIQ Frontend" /B cmd /c "cd startup-iq && npm run dev"

echo.
echo Frontend:  http://localhost:3000
echo Backend:   http://localhost:8000
echo Close this window to stop both servers.
echo.
start "" http://localhost:3000
pause >nul