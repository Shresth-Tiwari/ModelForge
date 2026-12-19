@echo off

title ModelForge Backend

echo =================================
echo       Welcome to ModelForge
echo =================================

cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    echo Virtual environment not found!
    echo Please create your venv first.
    pause
    exit /b 1
)

echo Activating virtual environment...

call venv\Scripts\activate.bat

echo Starting FastAPI server...

python -m uvicorn backend.app.main:app --reload

pause