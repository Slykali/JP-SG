@echo off
REM Build script for Windows

echo Building JetPhotos Desktop App...

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Build with PyInstaller
echo Building application...
pyinstaller build_app.spec --clean

echo Build complete! Check the 'dist' folder for the executable.
pause
