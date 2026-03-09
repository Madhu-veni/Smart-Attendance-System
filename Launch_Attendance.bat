@echo off
echo ==========================================
echo      SMART ATTENDANCE SYSTEM 
echo ==========================================
echo.
echo Installing requirements...
pip install -r requirements.txt >nul 2>&1

echo.
echo Starting Server on PORT 8081...
start /B python server.py
timeout /t 3 >nul

echo.
echo Launching Browser...
start http://localhost:8081/login.html

echo.
echo ==========================================
echo   SUCCESS! App is running.
echo   Use the browser window that just opened.
echo ==========================================
pause
