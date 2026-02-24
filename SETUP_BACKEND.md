# 🚀 Sky Gallery - Backend Setup (Quick Guide)

## ✅ Your Backend is Already Configured!

Your Supabase backend credentials are ready:
- **URL**: `https://puaoqerutmhupcnqmqzq.supabase.co`
- **Key**: Already in your `.env` file

## 📝 Just 2 Steps to Complete Setup

### Step 1: Run the SQL Schema

1. Go to your Supabase dashboard: https://supabase.com/dashboard
2. Select your project
3. Click **SQL Editor** (left sidebar)
4. Click **New Query**
5. Open the file `skygallery_schema.sql` from this project
6. **Copy ALL the SQL code**
7. **Paste into SQL Editor**
8. Click **Run** (or Cmd/Ctrl + Enter)

✅ **Database created!**

### Step 2: Create Storage Bucket

1. In Supabase dashboard, click **Storage** (left sidebar)
2. Click **"Create a new bucket"**
3. Name: `photos`
4. ✅ **Check "Public bucket"** (important!)
5. Click **"Create bucket"**

✅ **Storage created!**

## 🎉 Done!

Your backend is ready. The app will now:
- ✅ Store photos in cloud
- ✅ Save metadata in database
- ✅ Sync across devices
- ✅ Auto-backup

## 🧪 Test It

Run the app:
```bash
python desktop_app_supabase.py
```

You should see: **"✓ Supabase Connected"**

Try uploading a photo - it will appear in your Supabase dashboard!

## 📊 View Your Data

**In Supabase Dashboard:**
- **Table Editor** → `photos` table - See all photo metadata
- **Storage** → `photos` bucket - See all uploaded photos

## 🐛 Troubleshooting

**"Table does not exist"**
→ Run the SQL schema again

**"Bucket not found"**
→ Create the `photos` bucket (must be Public)

**"Connection failed"**
→ Check `.env` file exists with correct values

---

That's it! Your backend is ready to use! 🚀
