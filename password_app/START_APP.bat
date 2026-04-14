@echo off
echo.
echo  ==========================================
echo   PassForge - Password Generator Starting
echo  ==========================================
echo.

cd /d "%~dp0"

echo [1/3] Installing required Python libraries...
pip install flask flask-cors >nul 2>&1
if errorlevel 1 (
    python -m pip install flask flask-cors
)

echo [2/3] Starting backend server...
start "PassForge Backend" cmd /k "cd /d "%~dp0backend" && python app.py"

echo [3/3] Waiting for server...
timeout /t 3 /nobreak >nul

echo Opening PassForge in browser...
start "" "%~dp0frontend\index.html"

echo.
echo  App is running!
echo  Backend : http://localhost:5000
echo  Frontend: Open frontend/index.html in browser
echo.
pause
