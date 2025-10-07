@echo off
echo Starting Fake News Detection Platform...
echo.

echo Starting Backend Server...
start "Backend Server" cmd /k "cd /d %~dp0 && .venv\Scripts\activate && python app.py"

echo Waiting for backend to start...
timeout /t 3 /nobreak > nul

echo Starting Frontend Development Server...
start "Frontend Server" cmd /k "cd /d %~dp0 && npm run dev"

echo.
echo Both servers are starting up...
echo Backend: http://localhost:5000
echo Frontend: http://localhost:5173
echo.
pause
