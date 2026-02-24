@echo off
REM Build EXE for Windows

echo Building Windows EXE package...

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
pyinstaller build_app.spec --clean --noconfirm

echo.
echo Build complete! Check the 'dist' folder for SkyGallery.exe
echo.
echo To create an installer, you can use Inno Setup or NSIS.
echo.
pause
