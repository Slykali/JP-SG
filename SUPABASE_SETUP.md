# Supabase Integration Setup Guide

This guide will help you integrate your JetPhotos desktop app with Supabase for cloud storage and database management.

## What You Need

To integrate with Supabase, you'll need:

1. **Supabase Project URL** - Your project's API URL
2. **Supabase Service Role Key** - Your project's service role key (for admin operations)
3. **Supabase Storage Bucket** - A bucket named "photos" for storing images

## Step 1: Create Supabase Project

1. Go to [https://supabase.com](https://supabase.com)
2. Sign up or log in
3. Create a new project
4. Wait for the project to be set up (takes a few minutes)

## Step 2: Set Up Database

1. In your Supabase dashboard, go to **SQL Editor**
2. Open the file `supabase_schema.sql` from this project
3. Copy and paste the entire SQL into the SQL Editor
4. Click **Run** to execute the schema

This will create:
- `photos` table with all necessary columns
- Indexes for better performance
- Row Level Security policies

## Step 3: Set Up Storage

1. In your Supabase dashboard, go to **Storage**
2. Click **Create a new bucket**
3. Name it: `photos`
4. Make it **Public** (so photos can be accessed via URL)
5. Click **Create bucket**

## Step 4: Get Your Credentials

1. In your Supabase dashboard, go to **Settings** → **API**
2. Copy the following:
   - **Project URL** (looks like: `https://xxxxx.supabase.co`)
   - **service_role key** (under "Project API keys" - use the `service_role` key, NOT the `anon` key)

⚠️ **Important**: The `service_role` key has admin privileges. Keep it secret!

## Step 5: Configure the App

1. Create a `.env` file in the project root (same folder as `desktop_app.py`)
2. Add the following content:

```env
USE_SUPABASE=true
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your-service-role-key-here
```

Replace:
- `your-project-id` with your actual Supabase project ID
- `your-service-role-key-here` with your actual service role key

## Step 6: Install Dependencies

Make sure you have all dependencies installed:

```bash
pip install -r requirements.txt
```

## Step 7: Migrate Existing Data (Optional)

If you have existing photos in your local folders, you can migrate them to Supabase:

1. Make sure your `.env` file is configured correctly
2. Run the migration script:

```bash
python migrate_to_supabase.py
```

This will:
- Upload all photos from `pending/`, `accepted/`, and `rejected/` folders
- Preserve all metadata
- Organize photos by airport

## Step 8: Run the App

Use the Supabase-enabled version:

```bash
python desktop_app_supabase.py
```

Or if you want to use the original local-only version:

```bash
python desktop_app.py
```

## How It Works

### With Supabase Enabled:
- Photos are uploaded to Supabase Storage
- Metadata is stored in Supabase Database
- Photos are accessible from anywhere
- Multiple users can access the same data
- Data is backed up automatically

### Without Supabase (Local Mode):
- Photos are stored in local folders
- Metadata is stored in `.txt` files
- Only accessible on the local machine
- No cloud backup

## Troubleshooting

### "Supabase connection failed"
- Check your `.env` file exists and has correct values
- Verify your Supabase project is active
- Make sure you're using the `service_role` key, not the `anon` key

### "Storage bucket not found"
- Make sure you created a bucket named `photos`
- Verify the bucket is set to **Public**

### "Permission denied"
- Check your Row Level Security policies in Supabase
- The default policy allows all operations for service role
- If you need different permissions, adjust the policies in `supabase_schema.sql`

### "Upload failed"
- Check your internet connection
- Verify file size isn't too large (Supabase has limits)
- Check Supabase dashboard for error logs

## Security Notes

1. **Never commit your `.env` file** - It's already in `.gitignore`
2. **Keep your service_role key secret** - It has admin access
3. **For production**, consider using user authentication instead of service_role
4. **Set up proper RLS policies** if you need user-based access control

## Next Steps

- Set up user authentication for multiple screeners
- Add photo compression before upload
- Set up automatic backups
- Create a web interface using the same Supabase backend

## Support

If you encounter issues:
1. Check the Supabase dashboard logs
2. Verify all credentials are correct
3. Test the connection using the Supabase Python client directly
4. Check the console output when running the app
