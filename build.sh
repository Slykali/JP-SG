#!/bin/bash
# Build script for macOS and Linux

echo "Building JetPhotos Desktop App..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Build with PyInstaller
echo "Building application..."
pyinstaller build_app.spec --clean

echo "Build complete! Check the 'dist' folder for the executable."
