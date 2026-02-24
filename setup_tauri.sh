#!/bin/bash
# Tauri Setup Script for Sky Gallery

set -e

echo "🚀 Setting up Tauri for Sky Gallery..."

# Check if Rust is installed
if ! command -v rustc &> /dev/null; then
    echo "📦 Installing Rust..."
    curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
    source "$HOME/.cargo/env"
    echo "✅ Rust installed!"
else
    echo "✅ Rust already installed"
fi

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo "❌ npm is required but not found. Please install Node.js first."
    exit 1
fi

# Create Tauri project
echo "📁 Creating Tauri project..."
cd /Users/suloymans2suloymans2/Downloads/JP

# Check if project already exists
if [ -d "skygallery-tauri" ]; then
    echo "⚠️  skygallery-tauri directory already exists. Skipping creation."
else
    # Create Tauri project with npm
    npm create tauri-app@latest skygallery-tauri -- \
        --name skygallery \
        --template vanilla \
        --package-manager npm
    
    echo "✅ Tauri project created!"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "1. cd skygallery-tauri"
echo "2. npm install"
echo "3. npm run tauri dev  # Development mode"
echo "4. npm run tauri build  # Build for production"
