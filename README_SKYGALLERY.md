# Sky Gallery - Complete Setup

## ✅ Everything Ready!

Your **Sky Gallery** desktop app is configured with Supabase backend.

## 🚀 Quick Start

### 1. Set Up Backend (One Time)

**Run SQL Schema:**
1. Go to Supabase Dashboard → SQL Editor
2. Copy/paste code from `skygallery_schema.sql`
3. Click Run

**Create Storage:**
1. Go to Storage → Create bucket
2. Name: `photos`
3. Set to **Public**
4. Create

**See:** `SETUP_BACKEND.md` for detailed guide

### 2. Create .env File

```bash
cat > .env << 'EOF'
USE_SUPABASE=true
SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
EOF
```

### 3. Install & Run

```bash
pip install -r requirements.txt
python desktop_app_supabase.py
```

## 📦 Build Installable Packages

### macOS (DMG)
```bash
./build_dmg.sh
```
→ `dist/SkyGallery.dmg`

### Linux (DEB)
```bash
./build_deb.sh
```
→ `dist/skygallery_1.0.0_amd64.deb`

### Windows (EXE)
```cmd
build_exe.bat
```
→ `dist/SkyGallery.exe`

## 📁 Files

- `skygallery_schema.sql` - **Backend SQL** (run this in Supabase)
- `desktop_app_supabase.py` - Main app (with Supabase)
- `supabase_service.py` - Supabase integration
- `BACKEND_SETUP.md` - Detailed backend guide
- `SETUP_BACKEND.md` - Quick backend setup

## 🎯 What You Get

- ✅ Desktop app: **Sky Gallery**
- ✅ Cloud storage: Supabase
- ✅ Database: PostgreSQL (Supabase)
- ✅ Cross-platform: macOS, Linux, Windows
- ✅ Installable packages: DMG, DEB, EXE

## 📊 Backend Structure

**Database Tables:**
- `photos` - Photo metadata
- `users` - User accounts (optional)

**Storage:**
- `photos` bucket - All uploaded images

## 🎉 Ready to Use!

1. Run SQL schema in Supabase
2. Create storage bucket
3. Create `.env` file
4. Run the app or build packages

Everything is configured! 🚀
