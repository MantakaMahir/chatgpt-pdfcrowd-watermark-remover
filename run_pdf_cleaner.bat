@echo off
setlocal

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found. Install Python, then run this file again.
    pause
    exit /b 1
)

python -c "import fitz, flask" >nul 2>nul
if errorlevel 1 (
    echo Installing required packages...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Failed to install required packages.
        pause
        exit /b 1
    )
)

echo Starting PDF Footer Cleaner...
echo Open this address if the browser does not open automatically:
echo http://127.0.0.1:5000

start "" "http://127.0.0.1:5000"
python pdf_watermark_remover.py --web

pause
