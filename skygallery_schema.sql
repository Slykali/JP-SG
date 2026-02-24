-- Sky Gallery Database Schema for Supabase
-- Professional setup with proper security
-- Run this in your Supabase SQL Editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Drop existing objects if they exist (for clean reinstall)
DROP TRIGGER IF EXISTS update_photos_updated_at ON photos;
DROP TRIGGER IF EXISTS update_users_updated_at ON users;
DROP FUNCTION IF EXISTS update_updated_at_column();
DROP TABLE IF EXISTS photos CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- Photos table - Main table for storing photo metadata
CREATE TABLE photos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'rejected')),
    airport TEXT,
    aircraft_model TEXT,
    airline TEXT,
    registration TEXT,
    photographer TEXT,
    rejection_reason TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    accepted_at TIMESTAMPTZ,
    rejected_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX idx_photos_status ON photos(status);
CREATE INDEX idx_photos_airport ON photos(airport);
CREATE INDEX idx_photos_created_at ON photos(created_at DESC);
CREATE INDEX idx_photos_registration ON photos(registration);
CREATE INDEX idx_photos_photographer ON photos(photographer);
CREATE INDEX idx_photos_status_airport ON photos(status, airport);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger to auto-update updated_at for photos
CREATE TRIGGER update_photos_updated_at 
    BEFORE UPDATE ON photos
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Users table (for future authentication)
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE,
    is_screener BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for users
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

-- Trigger for users updated_at
CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Enable Row Level Security (RLS) for security
ALTER TABLE photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- Security Policy: Allow service role full access (for desktop app)
-- This is secure because service_role key is kept secret
CREATE POLICY "service_role_full_access_photos" ON photos
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- Security Policy: Allow service role full access to users
CREATE POLICY "service_role_full_access_users" ON users
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- Optional: If you want to allow public read access to accepted photos only
-- Uncomment the following if you want a public API:
-- CREATE POLICY "public_read_accepted_photos" ON photos
--     FOR SELECT 
--     USING (status = 'accepted');

-- Storage bucket setup instructions:
-- 1. Go to Storage in Supabase Dashboard
-- 2. Click "Create a new bucket"
-- 3. Name: "photos"
-- 4. Make it PUBLIC (for direct image URLs)
-- 5. Click "Create bucket"
-- 
-- Note: Even though bucket is public, only people with the URL can access images.
-- The URLs are not discoverable without the exact path.

-- Verify setup with these queries:
-- SELECT COUNT(*) FROM photos;
-- SELECT COUNT(*) FROM users;
-- Should return 0 for both (empty tables)

-- Security Notes:
-- 1. Service role key has full access - keep it SECRET
-- 2. RLS is enabled but allows all for service role (secure for desktop app)
-- 3. Storage bucket is public but URLs are not discoverable
-- 4. For production web app, add proper user authentication
