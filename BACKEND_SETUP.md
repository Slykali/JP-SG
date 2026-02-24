# Sky Gallery - Backend Setup Guide

Complete guide to set up your Supabase backend for Sky Gallery.

## 📋 Prerequisites

- Supabase account (free at [supabase.com](https://supabase.com))
- Your Supabase project URL and keys (already provided)

## 🚀 Step-by-Step Setup

### Step 1: Create Supabase Project (If Not Done)

1. Go to [https://supabase.com](https://supabase.com)
2. Sign up or log in
3. Click "New Project"
4. Fill in:
   - **Name**: Sky Gallery (or any name)
   - **Database Password**: Choose a strong password
   - **Region**: Choose closest to you
5. Click "Create new project"
6. Wait 2-3 minutes for setup

### Step 2: Set Up Database Schema

1. In your Supabase dashboard, go to **SQL Editor** (left sidebar)
2. Click **New Query**
3. Open the file `skygallery_schema.sql` from this project
4. **Copy the entire SQL code** from that file
5. **Paste it into the SQL Editor**
6. Click **Run** (or press Cmd/Ctrl + Enter)
7. You should see: "Success. No rows returned"

✅ **Database is now set up!**

### Step 3: Create Storage Bucket

1. In Supabase dashboard, go to **Storage** (left sidebar)
2. Click **"Create a new bucket"** button
3. Fill in:
   - **Name**: `photos` (exactly this name)
   - **Public bucket**: ✅ **Check this box** (important!)
4. Click **"Create bucket"**

✅ **Storage is now set up!**

### Step 4: Get Your API Credentials

1. Go to **Settings** → **API** (left sidebar)
2. You'll see:
   - **Project URL**: `https://puaoqerutmhupcnqmqzq.supabase.co` ✅ (you already have this)
   - **Project API keys**: 
     - `anon` key (public) - for client apps
     - `service_role` key (secret) - for admin/desktop app ✅ (you already have this)

✅ **You already have these credentials!**

### Step 5: Configure Your App

Create a `.env` file in the project root:

```env
USE_SUPABASE=true
SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
```

**Quick command:**
```bash
cat > .env << 'EOF'
USE_SUPABASE=true
SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
EOF
```

### Step 6: Test the Connection

Run the app:
```bash
python desktop_app_supabase.py
```

You should see:
- App starts successfully
- Status shows: "✓ Supabase Connected"
- You can upload photos

## ✅ Verification Checklist

- [ ] Database schema created (ran SQL in SQL Editor)
- [ ] Storage bucket "photos" created and set to Public
- [ ] `.env` file created with correct credentials
- [ ] App connects successfully
- [ ] Can upload a test photo
- [ ] Photo appears in Supabase Storage dashboard

## 🔍 Verify in Supabase Dashboard

### Check Database
1. Go to **Table Editor** → **photos**
2. Should see an empty table (or your photos if you've uploaded any)

### Check Storage
1. Go to **Storage** → **photos** bucket
2. Should see folders: `pending/`, `accepted/`, `rejected/`
3. Your uploaded photos will appear here

## 📊 Database Structure

### `photos` Table
- `id` - Unique identifier (UUID)
- `filename` - Generated unique filename
- `original_filename` - Original filename from user
- `storage_path` - Path in Supabase Storage
- `url` - Public URL to the photo
- `status` - pending | accepted | rejected
- `airport` - Airport code (e.g., LTFM)
- `aircraft_model` - Aircraft model
- `airline` - Airline name
- `registration` - Aircraft registration
- `photographer` - Photographer name
- `rejection_reason` - Reason if rejected
- `created_at` - Upload timestamp
- `accepted_at` - Acceptance timestamp
- `rejected_at` - Rejection timestamp
- `updated_at` - Last update timestamp

## 🔐 Security Notes

- **Service Role Key**: Has full admin access - keep it secret!
- **Row Level Security (RLS)**: Enabled but allows all for service role
- **Storage**: Public bucket allows anyone with URL to view photos
- **For production**: Consider adding user authentication

## 🐛 Troubleshooting

### "Table does not exist"
- Make sure you ran the SQL schema in SQL Editor
- Check for any errors in SQL Editor

### "Bucket not found"
- Verify bucket is named exactly `photos`
- Check it's set to Public

### "Permission denied"
- Verify you're using `service_role` key (not `anon` key)
- Check RLS policies are set correctly

### "Connection failed"
- Verify `.env` file exists and has correct values
- Check Supabase project is active (not paused)
- Verify internet connection

## 📝 Next Steps

1. ✅ Backend is set up
2. ✅ Test with the desktop app
3. ✅ Upload some test photos
4. ✅ Review photos in Supabase dashboard
5. 🚀 Build installable packages

## 🎉 You're Done!

Your backend is ready! The desktop app will now:
- Store photos in Supabase Storage
- Save metadata in Supabase Database
- Sync across all devices
- Backup automatically
