# JetPhotos Desktop App - Complete Setup Guide

## ✅ Everything is Ready!

Your JetPhotos desktop application is complete with:
- ✅ Cross-platform desktop app (macOS, Linux, Windows)
- ✅ Photo upload with metadata
- ✅ Screener panel for review
- ✅ Gallery view
- ✅ **Supabase integration** for cloud storage
- ✅ Migration tools for existing data

## Quick Start

### Option 1: Local Storage Only (No Setup Required)

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
python desktop_app.py
```

### Option 2: With Supabase (Cloud Storage)

1. **Set up Supabase** (see `SUPABASE_SETUP.md`)
2. **Create `.env` file**:
   ```env
   USE_SUPABASE=true
   SUPABASE_URL=https://your-project.supabase.co
   SUPABASE_KEY=your-service-role-key
   ```
3. **Run the Supabase-enabled app**:
   ```bash
   python desktop_app_supabase.py
   ```

## What I Need From You

To complete the Supabase integration, I need:

### 1. Supabase Credentials

From your Supabase dashboard (Settings → API):
- **Project URL**: `https://xxxxx.supabase.co`
- **Service Role Key**: The `service_role` key (not the `anon` key)

### 2. Supabase Setup Steps

You need to:
1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Run the SQL schema (`supabase_schema.sql`) in the SQL Editor
3. Create a storage bucket named `photos` (set to Public)
4. Share your credentials so I can test the connection

## Files Created

### Core Application
- `desktop_app.py` - Local storage version
- `desktop_app_supabase.py` - Supabase-enabled version
- `supabase_service.py` - Supabase integration service
- `requirements.txt` - Python dependencies

### Database & Migration
- `supabase_schema.sql` - Database schema for Supabase
- `migrate_to_supabase.py` - Script to migrate existing photos

### Build & Distribution
- `build_app.spec` - PyInstaller configuration
- `build.sh` - Build script for macOS/Linux
- `build.bat` - Build script for Windows

### Documentation
- `README_DESKTOP.md` - Main documentation
- `QUICKSTART.md` - Quick start guide
- `SUPABASE_SETUP.md` - Detailed Supabase setup
- `.env.example` - Environment variables template

## Next Steps

1. **If using Supabase**: Follow `SUPABASE_SETUP.md` and share your credentials
2. **If local only**: Just run `python desktop_app.py`
3. **To build for distribution**: Run `./build.sh` (macOS/Linux) or `build.bat` (Windows)

## Features

### Upload Photos
- Select photo file
- Enter metadata (airport, model, airline, registration, photographer)
- Auto-resize to 1280x853 if larger
- Upload to Supabase or save locally

### Screener Panel
- Review pending photos
- View photo preview and metadata
- Accept or reject with reasons
- Password protected

### Gallery
- Browse accepted photos
- Filter by airport
- View all metadata
- Works with both local and Supabase storage

## Troubleshooting

**"Module not found"**
```bash
pip install -r requirements.txt
```

**"Supabase connection failed"**
- Check `.env` file exists and has correct values
- Verify Supabase project is active
- Make sure you're using `service_role` key

**"Storage bucket not found"**
- Create bucket named `photos` in Supabase Storage
- Set it to Public

## Support

Everything is ready to go! Just:
1. Install dependencies: `pip install -r requirements.txt`
2. Run the app: `python desktop_app.py` or `python desktop_app_supabase.py`
3. For Supabase: Follow `SUPABASE_SETUP.md` and share your credentials
