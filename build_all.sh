#!/bin/bash
# Build all packages for distribution

echo "=========================================="
echo "JetPhotos - Build All Packages"
echo "=========================================="
echo ""

# Detect OS
OS="$(uname -s)"
case "${OS}" in
    Linux*)
        echo "Detected: Linux"
        echo "Building DEB package..."
        ./build_deb.sh
        ;;
    Darwin*)
        echo "Detected: macOS"
        echo "Building DMG package..."
        ./build_dmg.sh
        ;;
    *)
        echo "Unknown OS: ${OS}"
        echo "Please use the appropriate build script:"
        echo "  - macOS: ./build_dmg.sh"
        echo "  - Linux: ./build_deb.sh"
        echo "  - Windows: build_exe.bat"
        exit 1
        ;;
esac

echo ""
echo "=========================================="
echo "Build complete! Check the 'dist' folder"
echo "=========================================="
