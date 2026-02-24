# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

import os
from pathlib import Path

# Include .env file if it exists (CRITICAL - app won't work without it!)
datas = []
env_file = Path('.env')
if env_file.exists():
    # For macOS .app bundles, put .env in Resources folder
    # For Windows/Linux, put .env in root
    import sys
    if sys.platform == 'darwin':
        datas.append(('.env', 'Resources'))
        print("✓ .env file will be included in build (Resources folder)")
    else:
        datas.append(('.env', '.'))
        print("✓ .env file will be included in build (root folder)")
else:
    print("⚠️  WARNING: .env file not found! App will use default values.")

# Include local data lists
data_dir = Path('data')
if data_dir.exists():
    datas.append((str(data_dir), 'data'))
    print("✓ data/ folder will be included in build")

# Icon files
icon_ico = Path('Elegant cover image (1).ico')
icon_png = Path('Elegant cover image  (1).png')

# Determine icon based on platform
import sys
if sys.platform == 'win32':
    icon_path = str(icon_ico) if icon_ico.exists() else None
elif sys.platform == 'darwin':
    # macOS can use .icns or .png, we'll use .png
    icon_path = str(icon_png) if icon_png.exists() else None
else:
    # Linux
    icon_path = str(icon_png) if icon_png.exists() else None

if icon_path:
    print(f"✓ Using icon: {icon_path}")
else:
    print("⚠️  No icon file found")

a = Analysis(
    ['desktop_app_ultimate.py'],  # Main entry point
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=[
        'supabase', 
        'dotenv', 
        'PIL._tkinter_finder', 
        'supabase.lib', 
        'httpx',
        'desktop_app_supabase',  # Include ScreenerPanel and GalleryWindow
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SkyGallery',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # No console window
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,  # Icon for Windows/Linux
)

# For macOS, create .app bundle with Info.plist
# For Windows/Linux, just use the EXE
import sys
if sys.platform == 'darwin':
    app = BUNDLE(
        exe,
        name='SkyGallery.app',
        icon=icon_path,  # Icon for macOS
        bundle_identifier='com.skygallery.desktop',
        info_plist={
            'NSPrincipalClass': 'NSApplication',
            'NSHighResolutionCapable': 'True',
            'LSMinimumSystemVersion': '10.13',
            'NSRequiresAquaSystemAppearance': 'False',
            'NSHumanReadableCopyright': 'Copyright © 2024 Sky Gallery',
            'CFBundleShortVersionString': '3.0.0',
            'CFBundleVersion': '3.0.0',
            'NSAppTransportSecurity': {
                'NSAllowsArbitraryLoads': True,
            },
        },
    )
else:
    # Windows/Linux - just use the EXE
    app = exe
