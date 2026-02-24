# 🚀 Quick Build Guide

## Ready to Build Installable Packages!

Your app is configured with Supabase and ready to build.

## One-Command Build

### macOS
```bash
./build_dmg.sh
```
**Output:** `dist/JetPhotos.dmg`

### Linux
```bash
./build_deb.sh
```
**Output:** `dist/jetphotos_1.0.0_amd64.deb`

### Windows
```cmd
build_exe.bat
```
**Output:** `dist/JetPhotos.exe`

### Auto-Detect (macOS/Linux)
```bash
./build_all.sh
```

## What You Get

- **macOS**: `JetPhotos.dmg` - Users drag app to Applications
- **Linux**: `jetphotos_1.0.0_amd64.deb` - Users install with `sudo dpkg -i`
- **Windows**: `JetPhotos.exe` - Users double-click to run

## Before Building

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Test the app:
   ```bash
   python desktop_app_supabase.py
   ```
   Should show "✓ Supabase Connected"

## That's It!

Run the build script for your platform and you'll have installable packages ready to share!
