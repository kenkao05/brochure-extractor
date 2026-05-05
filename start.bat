@echo off
cd /d "%~dp0"
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10 or higher from python.org
    pause
    exit /b 1
)
if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)
if not exist ".venv\Lib\site-packages\flask" (
    echo Installing requirements...
    .venv\Scripts\pip install -r requirements.txt
)
echo Starting Brochure Extractor at http://localhost:5000
echo Open your browser and go to http://localhost:5000
.venv\Scripts\python app.py
pause
