@echo off
echo ==========================================
echo      REGISTER NEW STUDENT
echo ==========================================
echo.
echo Step 1: Capture Face Data (Look at the camera)
python capture_dataset.py
if %errorlevel% neq 0 (
    echo Capture failed or cancelled.
    pause
    exit /b
)

echo.
echo Step 2: Training Model with New Data...
python train.py
if %errorlevel% neq 0 (
    echo Training failed.
    pause
    exit /b
)

echo.
echo ==========================================
echo   SUCCESS! New student registered.
echo   Please RESTART the main application
echo   (Launch_Attendance.bat) to recognize 
echo   the new student.
echo ==========================================
pause
