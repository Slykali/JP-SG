# Build Guide - Creating Installable Packages

This guide shows you how to build installable packages (DMG, DEB, EXE) for distribution.

## Prerequisites

- Python 3.8 or higher
- All dependencies installed: `pip install -r requirements.txt`
- PyInstaller: `pip install pyinstaller`

### Platform-Specific Requirements

**macOS:**
- Xcode Command Line Tools
- `hdiutil` (comes with macOS)

**Linux:**
- `dpkg-deb` (for DEB packages)
- Usually: `sudo apt-get install dpkg-dev` or `sudo yum install dpkg`

**Windows:**
- Windows 10/11
- Python installed

## Quick Build

### macOS (DMG)
```bash
./build_dmg.sh
```
Result: `dist/JetPhotos.dmg`

### Linux (DEB)
```bash
./build_deb.sh
```
Result: `dist/jetphotos_1.0.0_amd64.deb`

### Windows (EXE)
```cmd
build_exe.bat
```
Result: `dist/JetPhotos.exe`

### Auto-Detect (macOS/Linux)
```bash
./build_all.sh
```

## Manual Build Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Build with PyInstaller
```bash
pyinstaller build_app.spec --clean
```

### 3. Create Package

#### macOS DMG
```bash
# Create DMG
hdiutil create -volname "JetPhotos" \
  -srcfolder dist/JetPhotos.app \
  -ov -format UDZO dist/JetPhotos.dmg
```

#### Linux DEB
```bash
# Create DEB structure
mkdir -p jetphotos_1.0.0/usr/bin
cp dist/JetPhotos jetphotos_1.0.0/usr/bin/
dpkg-deb --build jetphotos_1.0.0
```

#### Windows EXE
The EXE is already created by PyInstaller. For an installer, use:
- **Inno Setup** (free, recommended)
- **NSIS** (free)
- **WiX Toolset** (free, more complex)

## What Gets Built

### macOS
- `JetPhotos.app` - Application bundle
- `JetPhotos.dmg` - Disk image for distribution

### Linux
- `JetPhotos` - Executable binary
- `jetphotos_1.0.0_amd64.deb` - Debian package

### Windows
- `JetPhotos.exe` - Standalone executable

## Distribution

### macOS DMG
1. Users download `JetPhotos.dmg`
2. Double-click to mount
3. Drag `JetPhotos.app` to Applications folder
4. Eject DMG

### Linux DEB
1. Users download `.deb` file
2. Install: `sudo dpkg -i jetphotos_1.0.0_amd64.deb`
3. Or: `sudo apt install ./jetphotos_1.0.0_amd64.deb`

### Windows EXE
1. Users download `JetPhotos.exe`
2. Double-click to run
3. (Optional) Create installer for better UX)

## Troubleshooting

### "hdiutil: command not found"
- You're not on macOS
- Use `build_deb.sh` for Linux or `build_exe.bat` for Windows

### "dpkg-deb: command not found"
- Install: `sudo apt-get install dpkg-dev` (Ubuntu/Debian)
- Or: `sudo yum install dpkg` (RHEL/CentOS)

### "PyInstaller failed"
- Make sure all dependencies are installed
- Try: `pip install --upgrade pyinstaller`
- Check: `pyinstaller --version`

### App doesn't start
- Check console output: Run with `console=True` in spec file temporarily
- Verify `.env` file is included in build
- Test locally first: `python desktop_app_supabase.py`

## File Sizes

Expected sizes:
- macOS DMG: ~50-100 MB
- Linux DEB: ~50-100 MB
- Windows EXE: ~50-100 MB

## Code Signing (Optional)

### macOS
```bash
codesign --deep --force --verify --verbose \
  --sign "Developer ID Application: Your Name" \
  dist/JetPhotos.app
```

### Windows
Use `signtool.exe` with a code signing certificate.

## Next Steps

1. Test the built package on a clean system
2. Create release notes
3. Upload to your website
4. Share download links with users

## Notes

- The `.env` file with Supabase credentials is included in the build
- Users don't need to install Python or dependencies
- The app is self-contained and portable
- First launch may be slightly slower (extraction)
