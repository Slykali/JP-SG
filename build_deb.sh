#!/bin/bash
# Build DEB package for Linux

echo "Building Linux DEB package..."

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

# Create DEB package structure
APP_NAME="skygallery"
VERSION="1.0.0"
DEB_DIR="dist/${APP_NAME}_${VERSION}"
BINARY_PATH="dist/SkyGallery"

# Create DEB directory structure
mkdir -p "${DEB_DIR}/usr/bin"
mkdir -p "${DEB_DIR}/usr/share/applications"
mkdir -p "${DEB_DIR}/DEBIAN"

# Copy binary
cp "${BINARY_PATH}" "${DEB_DIR}/usr/bin/${APP_NAME}"
chmod +x "${DEB_DIR}/usr/bin/${APP_NAME}"

# Create desktop file
cat > "${DEB_DIR}/usr/share/applications/${APP_NAME}.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Sky Gallery
Comment=Aircraft Photo Management System
Exec=/usr/bin/${APP_NAME}
Icon=skygallery
Terminal=false
Categories=Graphics;Photography;
EOF

# Create control file
cat > "${DEB_DIR}/DEBIAN/control" << EOF
Package: ${APP_NAME}
Version: ${VERSION}
Section: graphics
Priority: optional
Architecture: amd64
Depends: libqt6core6, libqt6gui6, libqt6widgets6
Maintainer: Sky Gallery Team
Description: Aircraft Photo Management System
 A desktop application for managing and reviewing aircraft photos.
EOF

# Build DEB package
dpkg-deb --build "${DEB_DIR}" "dist/${APP_NAME}_${VERSION}_amd64.deb"

echo "✓ DEB package created: dist/${APP_NAME}_${VERSION}_amd64.deb"
