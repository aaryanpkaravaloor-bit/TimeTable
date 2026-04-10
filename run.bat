@echo off
echo ==========================================
echo  UKF Polytechnic College - Timetable System
echo ==========================================
echo.

REM Check if venv exists, create if not
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate venv
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt --quiet

REM Initialize database if not exists
if not exist "instance\timetable.db" (
    echo Initializing database with seed data...
    python db_init.py
)

REM Start the server
echo.
echo Starting server at http://127.0.0.1:5000
echo Login: admin / admin123
echo Press Ctrl+C to stop.
echo.
set FLASK_ENV=production
python run.py
pause
