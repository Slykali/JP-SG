# JetPhotos Desktop Application

A cross-platform desktop application for aircraft photo management, similar to JetPhotos. Built with PyQt6 for macOS, Linux, and Windows.

## Features

- **Photo Upload**: Upload aircraft photos with metadata (airport, model, airline, registration, photographer)
- **Screener Panel**: Review and approve/reject pending photos
- **Gallery**: Browse accepted photos organized by airport
- **Cross-Platform**: Works on macOS, Linux, and Windows

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

### Development Mode

Run the application directly:

```bash
python desktop_app.py
```

### Build for Distribution

#### macOS / Linux

```bash
chmod +x build.sh
./build.sh
```

The executable will be in the `dist` folder.

#### Windows

```cmd
build.bat
```

The executable will be in the `dist` folder.

## Usage

### Uploading Photos

1. Click "Upload Photo"
2. Fill in the form:
   - Photographer name
   - Airport code (e.g., LTFM, LTBA)
   - Aircraft model
   - Airline name
   - Registration (e.g., TC-ABC)
3. Select a photo file
4. Click "Upload"

Photos are automatically resized to 1280x853 if larger.

### Screener Panel

1. Click "Screener Panel"
2. Enter the screener password (default: `ruhi123123`)
3. Select a pending photo from the list
4. Review the photo and metadata
5. Click "Accept" or "Reject"
   - If rejecting, select a reason from the dropdown

### Gallery

1. Click "Gallery"
2. Select an airport from the list
3. Browse accepted photos for that airport

## File Structure

- `pending/` - Photos awaiting review
- `accepted/` - Approved photos organized by airport
- `rejected/` - Rejected photos with rejection reasons

Each photo has a corresponding `.txt` file with metadata in the format:
```
filename|airport|model|airline|registration|photographer
```

## Configuration

Edit `desktop_app.py` to change:
- `SCREENER_PASSWORD` - Default screener password
- `MAX_WIDTH, MAX_HEIGHT` - Maximum photo dimensions

## Building for Distribution

The application uses PyInstaller to create standalone executables. After building:

- **macOS**: You'll get a `JetPhotos.app` bundle
- **Linux**: You'll get a `JetPhotos` executable
- **Windows**: You'll get a `JetPhotos.exe` file

### Adding an Icon

1. Create or obtain an `.ico` file (Windows) or `.icns` file (macOS)
2. Update `build_app.spec` and set the `icon` parameter in the `EXE` section

### Code Signing (macOS)

For distribution on macOS, you may want to code sign the app:

```bash
codesign --deep --force --verify --verbose --sign "Developer ID Application: Your Name" dist/JetPhotos.app
```

## Troubleshooting

### Import Errors

If you get import errors, make sure all dependencies are installed:

```bash
pip install --upgrade -r requirements.txt
```

### Build Issues

If PyInstaller fails:
- Make sure you're using Python 3.8+
- Try cleaning the build: `pyinstaller build_app.spec --clean`
- Check that all dependencies are installed

## License

This project is provided as-is for educational and personal use.
