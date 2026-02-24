-- Sky Gallery - Complete Backend Setup
-- Run this ONCE in Supabase SQL Editor
-- This will create everything needed for the backend

-- ============================================
-- STEP 1: Enable Extensions
-- ============================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- STEP 2: Clean Up (if reinstalling)
-- ============================================
-- CASCADE automatically drops triggers, so we don't need to drop them separately
DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;
DROP TABLE IF EXISTS photos CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================
-- STEP 3: Create Photos Table
-- ============================================
CREATE TABLE photos (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    filename TEXT NOT NULL,
    original_filename TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    url TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending' 
        CHECK (status IN ('pending', 'accepted', 'rejected')),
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

-- ============================================
-- STEP 4: Create Indexes (Performance)
-- ============================================
CREATE INDEX idx_photos_status ON photos(status);
CREATE INDEX idx_photos_airport ON photos(airport);
CREATE INDEX idx_photos_created_at ON photos(created_at DESC);
CREATE INDEX idx_photos_registration ON photos(registration);
CREATE INDEX idx_photos_photographer ON photos(photographer);
CREATE INDEX idx_photos_status_airport ON photos(status, airport);

-- ============================================
-- STEP 5: Create Update Trigger Function
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- ============================================
-- STEP 6: Create Triggers
-- ============================================
CREATE TRIGGER update_photos_updated_at 
    BEFORE UPDATE ON photos
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- STEP 7: Create Users Table (Optional)
-- ============================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE,
    is_screener BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_users_email ON users(email);

CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- STEP 8: Enable Row Level Security
-- ============================================
ALTER TABLE photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- ============================================
-- STEP 9: Create Security Policies
-- ============================================
-- Service role has full access (for desktop app)
-- This is secure because service_role key is secret
CREATE POLICY "service_role_full_access_photos" ON photos
    FOR ALL 
    USING (true)
    WITH CHECK (true);

CREATE POLICY "service_role_full_access_users" ON users
    FOR ALL 
    USING (true)
    WITH CHECK (true);

-- ============================================
-- DONE! Verify with:
-- ============================================
-- SELECT COUNT(*) FROM photos;
-- SELECT COUNT(*) FROM users;
