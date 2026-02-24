#!/bin/bash
# Build DMG for macOS

echo "Building macOS DMG package..."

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
pyinstaller build_app.spec --clean --noconfirm

# Check if app was built successfully
APP_NAME="SkyGallery"
APP_PATH="dist/${APP_NAME}.app"

if [ ! -d "${APP_PATH}" ]; then
    echo "❌ ERROR: ${APP_PATH} not found! Build failed."
    exit 1
fi

# Make sure app is executable
chmod +x "${APP_PATH}/Contents/MacOS/SkyGallery"

# Remove quarantine attribute (allows app to run without Gatekeeper warning)
xattr -cr "${APP_PATH}" 2>/dev/null || true

# Remove extended attributes that might block execution
xattr -d com.apple.quarantine "${APP_PATH}" 2>/dev/null || true

# Create DMG
echo "Creating DMG package..."

DMG_NAME="${APP_NAME}.dmg"
DMG_TEMP="dist/dmg_temp"
DMG_FINAL="dist/${DMG_NAME}"

# Create temporary directory for DMG
rm -rf "${DMG_TEMP}"
mkdir -p "${DMG_TEMP}"

# Copy app to temp directory
cp -R "${APP_PATH}" "${DMG_TEMP}/"

# Remove quarantine from copied app too
xattr -cr "${DMG_TEMP}/${APP_NAME}.app" 2>/dev/null || true
xattr -d com.apple.quarantine "${DMG_TEMP}/${APP_NAME}.app" 2>/dev/null || true

# Create Applications symlink
ln -s /Applications "${DMG_TEMP}/Applications"

# Create a README file (English and Turkish)
cat > "${DMG_TEMP}/README.txt" << 'EOF'
═══════════════════════════════════════════════════════════
                    SKY GALLERY
═══════════════════════════════════════════════════════════

⚠️  BETA VERSION - This app is currently in beta.
    We will try to fix all problems in the next release.

⚠️  VERSIYON BETA - Bu uygulama şu anda beta aşamasındadır.
    Tüm sorunları bir sonraki sürümde düzeltmeye çalışacağız.

═══════════════════════════════════════════════════════════
              IMPORTANT: APP STARTUP TIME
              ÖNEMLİ: UYGULAMA AÇILIŞ SÜRESİ
═══════════════════════════════════════════════════════════

⏱️  The app may take up to 2 minutes to open on first launch.
    Please be patient and DO NOT force quit the application.
    Wait for it to fully load.

⏱️  Uygulama ilk açılışta 2 dakikaya kadar sürebilir.
    Lütfen sabırlı olun ve uygulamayı ZORLA KAPATMAYIN.
    Tamamen yüklenmesini bekleyin.

💡 If the app seems frozen, wait at least 2 minutes before
   trying to force quit. The app is connecting to the cloud
   and loading data in the background.

💡 Uygulama donmuş gibi görünüyorsa, zorla kapatmadan önce
   en az 2 dakika bekleyin. Uygulama arka planda buluta
   bağlanıyor ve veri yüklüyor.

═══════════════════════════════════════════════════════════
                    INSTALLATION / KURULUM
═══════════════════════════════════════════════════════════

1. Drag SkyGallery.app to Applications folder
   SkyGallery.app'ı Applications klasörüne sürükleyin

2. Open Applications folder
   Applications klasörünü açın

3. Double-click SkyGallery.app to launch
   SkyGallery.app'a çift tıklayarak başlatın

4. WAIT PATIENTLY - The app may take up to 2 minutes to open
   SABIRLA BEKLEYİN - Uygulama açılması 2 dakikaya kadar sürebilir

═══════════════════════════════════════════════════════════
                    TROUBLESHOOTING / SORUN GİDERME
═══════════════════════════════════════════════════════════

If the app doesn't open:
Uygulama açılmazsa:

• Wait at least 2 minutes before trying anything else
  Başka bir şey denemeden önce en az 2 dakika bekleyin

• Right-click SkyGallery.app → Open
  SkyGallery.app'a sağ tıklayın → Open

• Or run in terminal:
  Veya terminalden çalıştırın:
  xattr -cr /Applications/SkyGallery.app

• Or: System Preferences → Security → Allow
  Veya: Sistem Tercihleri → Güvenlik → İzin Ver

═══════════════════════════════════════════════════════════

Enjoy! / Keyifli Kullanımlar!
EOF

# Create DMG with proper settings
hdiutil create -volname "${APP_NAME}" \
    -srcfolder "${DMG_TEMP}" \
    -ov \
    -format UDZO \
    -fs HFS+ \
    -imagekey zlib-level=9 \
    "${DMG_FINAL}"

# Clean up
rm -rf "${DMG_TEMP}"

# Remove quarantine from DMG itself
xattr -cr "${DMG_FINAL}" 2>/dev/null || true

echo "✓ DMG created: ${DMG_FINAL}"
echo "✓ App is executable and ready to use!"
echo ""
echo "📋 IMPORTANT: If app doesn't open from DMG:"
echo "   1. Right-click SkyGallery.app → Open"
echo "   2. Or run: xattr -cr /Applications/SkyGallery.app"
echo "   3. Or: System Preferences → Security → Allow"