# Quick Start Guide

## For Users

### Running the App

1. **Install Python** (if not already installed)
   - Download from https://www.python.org/downloads/
   - Make sure to check "Add Python to PATH" during installation

2. **Install the app dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app**
   ```bash
   python desktop_app.py
   ```

### First Time Setup

1. The app will create three folders automatically:
   - `pending/` - Photos waiting for review
   - `accepted/` - Approved photos
   - `rejected/` - Rejected photos

2. Default screener password: `ruhi123123`
   - Change this in `desktop_app.py` (line 30) for security

## For Developers

### Building Standalone Executables

#### macOS
```bash
./build.sh
```
Result: `dist/JetPhotos.app`

#### Linux
```bash
./build.sh
```
Result: `dist/JetPhotos`

#### Windows
```cmd
build.bat
```
Result: `dist/JetPhotos.exe`

### Distributing Your App

After building, you can:
1. Zip the executable from the `dist` folder
2. Upload to your website
3. Users can download and run without installing Python

### Customization

- **Change password**: Edit `SCREENER_PASSWORD` in `desktop_app.py`
- **Change max photo size**: Edit `MAX_WIDTH` and `MAX_HEIGHT` in `desktop_app.py`
- **Add app icon**: Update `icon` in `build_app.spec`

## Troubleshooting

**"Module not found" error?**
- Run: `pip install -r requirements.txt`

**App won't start?**
- Make sure Python 3.8+ is installed
- Check that all dependencies are installed

**Build fails?**
- Make sure PyInstaller is installed: `pip install pyinstaller`
- Try: `pyinstaller build_app.spec --clean`
