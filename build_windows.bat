@echo off
REM Build Windows EXE for Sky Gallery
REM This script builds the application for Windows

echo ========================================
echo   BUILDING SKY GALLERY FOR WINDOWS
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Check if .env exists
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Creating .env with default values...
    (
        echo USE_SUPABASE=true
        echo SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
        echo SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
    ) > .env
    echo .env file created.
)

REM Build with PyInstaller
echo.
echo Building application with PyInstaller...
pyinstaller build_app.spec --clean --noconfirm
if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

REM Check if EXE was built
if exist "dist\SkyGallery.exe" (
    echo.
    echo ========================================
    echo   BUILD SUCCESSFUL!
    echo ========================================
    echo.
    echo Executable location: dist\SkyGallery.exe
    echo.
    echo You can now:
    echo   1. Test the EXE by double-clicking it
    echo   2. Create an installer using Inno Setup or NSIS
    echo.
) else (
    echo.
    echo ERROR: SkyGallery.exe not found in dist folder!
    echo Build may have failed.
    pause
    exit /b 1
)

pause
