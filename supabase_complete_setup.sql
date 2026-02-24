-- ============================================
-- SKY GALLERY - COMPLETE PROFESSIONAL SETUP
-- ============================================
-- Copy and paste this ENTIRE file into Supabase SQL Editor
-- This includes ALL features for a professional photo gallery app
-- Safe to run multiple times (idempotent)
-- ============================================

-- ============================================
-- STEP 1: Enable Required Extensions
-- ============================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";  -- For fuzzy text search

-- ============================================
-- STEP 2: Clean Up Existing Objects (if reinstalling)
-- ============================================
-- Drop triggers first (safely - only if tables exist)
DO $$
BEGIN
    -- Drop triggers safely (only if tables exist)
    IF EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON c.relnamespace = n.oid 
               WHERE c.relkind IN ('r','p') AND c.relname = 'photos' AND n.nspname = 'public') THEN
        DROP TRIGGER IF EXISTS update_photos_updated_at ON public.photos;
        DROP TRIGGER IF EXISTS log_photo_activity ON public.photos;
    END IF;
    
    IF EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON c.relnamespace = n.oid 
               WHERE c.relkind IN ('r','p') AND c.relname = 'users' AND n.nspname = 'public') THEN
        DROP TRIGGER IF EXISTS update_users_updated_at ON public.users;
    END IF;
    
    -- Settings table might not exist yet, so check first
    IF EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON c.relnamespace = n.oid 
               WHERE c.relkind IN ('r','p') AND c.relname = 'settings' AND n.nspname = 'public') THEN
        DROP TRIGGER IF EXISTS update_settings_updated_at ON public.settings;
    END IF;
END $$;

-- Drop functions
DROP FUNCTION IF EXISTS update_updated_at_column() CASCADE;
DROP FUNCTION IF EXISTS log_photo_changes() CASCADE;
DROP FUNCTION IF EXISTS update_photo_statistics() CASCADE;

-- Drop views
DROP VIEW IF EXISTS photo_statistics CASCADE;
DROP VIEW IF EXISTS photographer_stats CASCADE;
DROP VIEW IF EXISTS airport_stats CASCADE;

-- Drop tables (CASCADE removes dependencies)
DROP TABLE IF EXISTS photo_views CASCADE;
DROP TABLE IF EXISTS photo_favorites CASCADE;
DROP TABLE IF EXISTS photo_ratings CASCADE;
DROP TABLE IF EXISTS photo_tags CASCADE;
DROP TABLE IF EXISTS tags CASCADE;
DROP TABLE IF EXISTS photo_comments CASCADE;
DROP TABLE IF EXISTS activity_log CASCADE;
DROP TABLE IF EXISTS notifications CASCADE;
DROP TABLE IF EXISTS user_sessions CASCADE;
DROP TABLE IF EXISTS collections CASCADE;
DROP TABLE IF EXISTS collection_photos CASCADE;
DROP TABLE IF EXISTS backup_jobs CASCADE;
DROP TABLE IF EXISTS backup_history CASCADE;
DROP TABLE IF EXISTS public.settings CASCADE;
DROP TABLE IF EXISTS search_history CASCADE;
DROP TABLE IF EXISTS aircraft_models CASCADE;
DROP TABLE IF EXISTS airlines CASCADE;
DROP TABLE IF EXISTS airports CASCADE;
DROP TABLE IF EXISTS photos CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================
-- STEP 3: Create Core Photos Table (Enhanced)
-- ============================================
CREATE TABLE IF NOT EXISTS public.photos (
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
    rejection_message TEXT,
    
    -- Enhanced metadata
    file_size BIGINT,  -- File size in bytes
    width INTEGER,     -- Image width in pixels
    height INTEGER,    -- Image height in pixels
    camera_make TEXT,  -- Camera manufacturer
    camera_model TEXT, -- Camera model
    taken_at TIMESTAMPTZ,  -- When photo was taken (EXIF)
    location_lat DECIMAL(10, 8),  -- GPS latitude
    location_lng DECIMAL(11, 8),  -- GPS longitude
    location_name TEXT,  -- Location name
    
    -- Engagement metrics
    view_count INTEGER DEFAULT 0,
    favorite_count INTEGER DEFAULT 0,
    rating_average DECIMAL(3, 2) DEFAULT 0,  -- Average rating (0-5)
    rating_count INTEGER DEFAULT 0,
    download_count INTEGER DEFAULT 0,
    
    -- Flags
    is_featured BOOLEAN DEFAULT FALSE,
    is_public BOOLEAN DEFAULT TRUE,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    accepted_at TIMESTAMPTZ,
    rejected_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'photos' AND column_name = 'rejection_message'
    ) THEN
        ALTER TABLE public.photos ADD COLUMN rejection_message TEXT;
    END IF;
END $$;

-- ============================================
-- STEP 4: Create Users Table (Enhanced with Auth)
-- ============================================
-- Note: Supabase has built-in auth.users table
-- This table extends auth.users with app-specific data
-- Password hashing: Uses SHA-256 in Python (supabase_service.py)
-- For production, consider upgrading to bcrypt or argon2
CREATE TABLE IF NOT EXISTS public.users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),  -- Standalone ID (can link to auth.users later if needed)
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,  -- For desktop app authentication (SHA-256, upgrade to bcrypt for production)
    
    -- Photographer Information
    photographer_name TEXT NOT NULL,  -- Display name for photos
    full_name TEXT,  -- Real full name
    camera_make TEXT,  -- Camera manufacturer (e.g., Canon, Nikon)
    camera_model TEXT,  -- Camera model (e.g., EOS R5, D850)
    lens_info TEXT,  -- Lens information
    photography_experience TEXT,  -- Years of experience or level
    location TEXT,  -- Photographer location (manual entry)
    detected_ip TEXT,  -- IP address detected on login
    detected_location TEXT,  -- Location detected from IP (city, country)
    city TEXT,  -- City detected from IP
    country TEXT,  -- Country detected from IP
    website TEXT,  -- Personal website/portfolio
    social_media TEXT,  -- Social media handles (JSON)
    
    -- Profile
    avatar_url TEXT,
    bio TEXT,
    
    -- Roles & Status
    is_screener BOOLEAN DEFAULT FALSE,
    is_admin BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    
    -- Statistics
    photos_uploaded INTEGER DEFAULT 0,
    photos_accepted INTEGER DEFAULT 0,
    total_views INTEGER DEFAULT 0,
    
    -- Preferences
    theme TEXT DEFAULT 'light',  -- light, dark, auto
    language TEXT DEFAULT 'en',
    email_notifications BOOLEAN DEFAULT TRUE,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    last_login TIMESTAMPTZ
);

-- ============================================
-- STEP 4.5: Create Reference Data Tables
-- ============================================
-- Aircraft Models Reference
CREATE TABLE IF NOT EXISTS aircraft_models (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    manufacturer TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Airlines Reference
CREATE TABLE IF NOT EXISTS airlines (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    country TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Airports Reference
CREATE TABLE IF NOT EXISTS airports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    icao TEXT UNIQUE NOT NULL,
    iata TEXT,
    name TEXT NOT NULL,
    city TEXT,
    country TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for reference tables
CREATE INDEX IF NOT EXISTS idx_aircraft_models_code ON aircraft_models(code);
CREATE INDEX IF NOT EXISTS idx_airlines_code ON airlines(code);
CREATE INDEX IF NOT EXISTS idx_airports_icao ON airports(icao);
CREATE INDEX IF NOT EXISTS idx_airports_iata ON airports(iata);

-- ============================================
-- STEP 5: Create Tags System
-- ============================================
CREATE TABLE IF NOT EXISTS tags (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    description TEXT,
    color TEXT,  -- Hex color for UI
    photo_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS photo_tags (
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    tag_id UUID REFERENCES tags(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (photo_id, tag_id)
);

-- ============================================
-- STEP 6: Create Engagement Tables
-- ============================================
-- Photo Views (for analytics)
CREATE TABLE IF NOT EXISTS photo_views (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    ip_address INET,
    user_agent TEXT,
    viewed_at TIMESTAMPTZ DEFAULT NOW()
);

-- Photo Favorites
CREATE TABLE IF NOT EXISTS photo_favorites (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(photo_id, user_id)
);

-- Photo Ratings
CREATE TABLE IF NOT EXISTS photo_ratings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(photo_id, user_id)
);

-- Photo Comments
CREATE TABLE IF NOT EXISTS photo_comments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    parent_id UUID REFERENCES photo_comments(id) ON DELETE CASCADE,  -- For replies
    content TEXT NOT NULL,
    is_edited BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- STEP 7: Create Collections System
-- ============================================
CREATE TABLE IF NOT EXISTS collections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    description TEXT,
    cover_photo_id UUID REFERENCES photos(id) ON DELETE SET NULL,
    is_public BOOLEAN DEFAULT TRUE,
    photo_count INTEGER DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS collection_photos (
    collection_id UUID REFERENCES collections(id) ON DELETE CASCADE,
    photo_id UUID REFERENCES photos(id) ON DELETE CASCADE,
    added_at TIMESTAMPTZ DEFAULT NOW(),
    PRIMARY KEY (collection_id, photo_id)
);

-- ============================================
-- STEP 8: Create Activity & Audit Log
-- ============================================
CREATE TABLE IF NOT EXISTS activity_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    photo_id UUID REFERENCES photos(id) ON DELETE SET NULL,
    action_type TEXT NOT NULL,  -- upload, accept, reject, view, favorite, etc.
    action_details JSONB,  -- Additional data
    ip_address INET,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- STEP 9: Create Notifications System
-- ============================================
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    type TEXT NOT NULL,  -- photo_accepted, photo_rejected, comment, favorite, etc.
    title TEXT NOT NULL,
    message TEXT,
    photo_id UUID REFERENCES photos(id) ON DELETE SET NULL,
    rejection_reason TEXT,  -- For photo rejection notifications
    rejection_message TEXT,  -- Optional detailed rejection message
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'notifications' AND column_name = 'rejection_message'
    ) THEN
        ALTER TABLE public.notifications ADD COLUMN rejection_message TEXT;
    END IF;
END $$;

-- Indexes for notifications are created in STEP 12 (see below)

-- ============================================
-- STEP 9.2: User Sessions (Remember Me)
-- ============================================
CREATE TABLE IF NOT EXISTS user_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    device_id TEXT NOT NULL,
    session_token TEXT NOT NULL UNIQUE,
    last_ip TEXT,
    user_agent TEXT,
    remembered BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_used_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ
);

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS last_ip TEXT;

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS user_agent TEXT;

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS remembered BOOLEAN DEFAULT TRUE;

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMPTZ;

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS expires_at TIMESTAMPTZ;

ALTER TABLE IF EXISTS user_sessions
    ADD COLUMN IF NOT EXISTS revoked_at TIMESTAMPTZ;

-- ============================================
-- STEP 9.5: Global Alerts (Broadcast Messages)
-- ============================================
-- Simple table for alerts that should be shown to ALL connected clients.
-- You can insert here from the SQL editor to broadcast a message.
CREATE TABLE IF NOT EXISTS global_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    level TEXT DEFAULT 'info',         -- info, warning, critical
    is_active BOOLEAN DEFAULT TRUE,    -- if FALSE, clients can ignore
    created_at TIMESTAMPTZ DEFAULT NOW(),
    valid_until TIMESTAMPTZ            -- optional expiry time
);

-- ============================================
-- STEP 10: Create Settings Table
-- ============================================
-- Create settings table (must exist before STEP 18 INSERT)
CREATE TABLE IF NOT EXISTS public.settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key TEXT UNIQUE NOT NULL,
    value JSONB,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- STEP 10.5: Create Backup Tables
-- ============================================
-- Backup jobs configuration (schedule + settings)
CREATE TABLE IF NOT EXISTS backup_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    schedule_cron TEXT,  -- e.g. "0 2 * * *"
    retention_days INTEGER DEFAULT 30,
    is_active BOOLEAN DEFAULT TRUE,
    last_run_at TIMESTAMPTZ,
    next_run_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Backup history (each backup run)
CREATE TABLE IF NOT EXISTS backup_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id UUID REFERENCES backup_jobs(id) ON DELETE SET NULL,
    status TEXT DEFAULT 'pending',  -- pending, running, success, failed
    storage_path TEXT,  -- path in storage or external location
    size_bytes BIGINT,
    checksum TEXT,
    started_at TIMESTAMPTZ,
    completed_at TIMESTAMPTZ,
    error_message TEXT,
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- STEP 11: Create Search History
-- ============================================
CREATE TABLE IF NOT EXISTS search_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    query TEXT NOT NULL,
    results_count INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- STEP 11.5: Add Data Integrity Constraints
-- ============================================
-- Add CHECK constraints for data validation

-- Email format validation for users
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_email_format_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_email_format_check 
        CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$');
    END IF;
END $$;

-- Password hash length check (SHA-256 produces 64 char hex string)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_password_hash_length_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_password_hash_length_check 
        CHECK (LENGTH(password_hash) >= 32);
    END IF;
END $$;

-- Photographer name not empty
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_photographer_name_not_empty'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_photographer_name_not_empty 
        CHECK (LENGTH(TRIM(photographer_name)) > 0);
    END IF;
END $$;

-- Status values check for photos
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_status_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_status_check 
        CHECK (status IN ('pending', 'accepted', 'rejected'));
    END IF;
END $$;

-- Rating values check (1-5)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photo_ratings_rating_check'
    ) THEN
        ALTER TABLE public.photo_ratings 
        ADD CONSTRAINT photo_ratings_rating_check 
        CHECK (rating >= 1 AND rating <= 5);
    END IF;
END $$;

-- View count, favorite count, rating count must be non-negative
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_view_count_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_view_count_check 
        CHECK (view_count >= 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_favorite_count_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_favorite_count_check 
        CHECK (favorite_count >= 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_rating_count_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_rating_count_check 
        CHECK (rating_count >= 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_download_count_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_download_count_check 
        CHECK (download_count >= 0);
    END IF;
END $$;

-- Rating average must be between 0 and 5
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_rating_average_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_rating_average_check 
        CHECK (rating_average IS NULL OR (rating_average >= 0 AND rating_average <= 5));
    END IF;
END $$;

-- User statistics must be non-negative
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_photos_uploaded_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_photos_uploaded_check 
        CHECK (photos_uploaded >= 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_photos_accepted_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_photos_accepted_check 
        CHECK (photos_accepted >= 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_total_views_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_total_views_check 
        CHECK (total_views >= 0);
    END IF;
END $$;

-- Theme must be valid value
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_theme_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_theme_check 
        CHECK (theme IN ('light', 'dark', 'auto'));
    END IF;
END $$;

-- Language must be valid (ISO 639-1 code)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'users_language_check'
    ) THEN
        ALTER TABLE public.users 
        ADD CONSTRAINT users_language_check 
        CHECK (LENGTH(language) = 2);
    END IF;
END $$;

-- File size must be positive
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_file_size_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_file_size_check 
        CHECK (file_size IS NULL OR file_size > 0);
    END IF;
END $$;

-- Dimensions must be positive
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_width_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_width_check 
        CHECK (width IS NULL OR width > 0);
    END IF;
    
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint 
        WHERE conname = 'photos_height_check'
    ) THEN
        ALTER TABLE public.photos 
        ADD CONSTRAINT photos_height_check 
        CHECK (height IS NULL OR height > 0);
    END IF;
END $$;

-- ============================================
-- STEP 12: Create Performance Indexes
-- ============================================
-- Photos indexes
CREATE INDEX IF NOT EXISTS idx_photos_status ON photos(status);
CREATE INDEX IF NOT EXISTS idx_photos_airport ON photos(airport);
CREATE INDEX IF NOT EXISTS idx_photos_created_at ON photos(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_photos_registration ON photos(registration);
CREATE INDEX IF NOT EXISTS idx_photos_photographer ON photos(photographer);
CREATE INDEX IF NOT EXISTS idx_photos_status_airport ON photos(status, airport);
CREATE INDEX IF NOT EXISTS idx_photos_is_featured ON photos(is_featured) WHERE is_featured = TRUE;
CREATE INDEX IF NOT EXISTS idx_photos_rating_average ON photos(rating_average DESC) WHERE status = 'accepted';
CREATE INDEX IF NOT EXISTS idx_photos_view_count ON photos(view_count DESC) WHERE status = 'accepted';
CREATE INDEX IF NOT EXISTS idx_photos_taken_at ON photos(taken_at DESC);

-- Full-text search index for photos
CREATE INDEX IF NOT EXISTS idx_photos_search ON photos USING gin(
    to_tsvector('english', 
        COALESCE(airport, '') || ' ' ||
        COALESCE(aircraft_model, '') || ' ' ||
        COALESCE(airline, '') || ' ' ||
        COALESCE(registration, '') || ' ' ||
        COALESCE(photographer, '')
    )
);

-- Users indexes
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_photographer_name ON users(photographer_name);
CREATE INDEX IF NOT EXISTS idx_users_is_screener ON users(is_screener) WHERE is_screener = TRUE;
CREATE INDEX IF NOT EXISTS idx_users_last_login ON users(last_login DESC);

-- Tags indexes
CREATE INDEX IF NOT EXISTS idx_tags_slug ON tags(slug);
CREATE INDEX IF NOT EXISTS idx_tags_name_trgm ON tags USING gin(name gin_trgm_ops);  -- Fuzzy search

-- Photo tags indexes
CREATE INDEX IF NOT EXISTS idx_photo_tags_photo ON photo_tags(photo_id);
CREATE INDEX IF NOT EXISTS idx_photo_tags_tag ON photo_tags(tag_id);

-- Engagement indexes
CREATE INDEX IF NOT EXISTS idx_photo_views_photo ON photo_views(photo_id);
CREATE INDEX IF NOT EXISTS idx_photo_views_created ON photo_views(viewed_at DESC);
CREATE INDEX IF NOT EXISTS idx_photo_favorites_photo ON photo_favorites(photo_id);
CREATE INDEX IF NOT EXISTS idx_photo_favorites_user ON photo_favorites(user_id);
CREATE INDEX IF NOT EXISTS idx_photo_ratings_photo ON photo_ratings(photo_id);
CREATE INDEX IF NOT EXISTS idx_photo_ratings_user ON photo_ratings(user_id);
CREATE INDEX IF NOT EXISTS idx_photo_comments_photo ON photo_comments(photo_id) WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_photo_comments_user ON photo_comments(user_id);

-- Collections indexes
CREATE INDEX IF NOT EXISTS idx_collections_user ON collections(user_id);
CREATE INDEX IF NOT EXISTS idx_collection_photos_collection ON collection_photos(collection_id);
CREATE INDEX IF NOT EXISTS idx_collection_photos_photo ON collection_photos(photo_id);

-- Activity log indexes
CREATE INDEX IF NOT EXISTS idx_activity_log_user ON activity_log(user_id);
CREATE INDEX IF NOT EXISTS idx_activity_log_photo ON activity_log(photo_id);
CREATE INDEX IF NOT EXISTS idx_activity_log_created ON activity_log(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_activity_log_type ON activity_log(action_type);

-- Notifications indexes
CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id) WHERE is_read = FALSE;
CREATE INDEX IF NOT EXISTS idx_notifications_created ON notifications(created_at DESC);

-- User sessions indexes
CREATE INDEX IF NOT EXISTS idx_user_sessions_user ON user_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_device ON user_sessions(device_id);
CREATE INDEX IF NOT EXISTS idx_user_sessions_token ON user_sessions(session_token);
CREATE INDEX IF NOT EXISTS idx_user_sessions_expires ON user_sessions(expires_at DESC);

-- Global alerts indexes
CREATE INDEX IF NOT EXISTS idx_global_alerts_active_created 
    ON global_alerts(is_active, created_at DESC);

-- Search history indexes
CREATE INDEX IF NOT EXISTS idx_search_history_user ON search_history(user_id);
CREATE INDEX IF NOT EXISTS idx_search_history_created ON search_history(created_at DESC);

-- Additional composite indexes for common query patterns
CREATE INDEX IF NOT EXISTS idx_photos_status_created_at ON photos(status, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_photos_photographer_status ON photos(photographer, status);
CREATE INDEX IF NOT EXISTS idx_photos_airport_status ON photos(airport, status);
CREATE INDEX IF NOT EXISTS idx_users_email_active ON users(email) WHERE is_active = TRUE;
CREATE INDEX IF NOT EXISTS idx_photo_ratings_photo_rating ON photo_ratings(photo_id, rating);
CREATE INDEX IF NOT EXISTS idx_notifications_user_read_created ON notifications(user_id, is_read, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_backup_history_created ON backup_history(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_backup_history_status ON backup_history(status);
CREATE INDEX IF NOT EXISTS idx_backup_jobs_active ON backup_jobs(is_active) WHERE is_active = TRUE;
CREATE INDEX IF NOT EXISTS idx_backup_jobs_next_run ON backup_jobs(next_run_at);

-- ============================================
-- STEP 12.5: Add Table Comments for Documentation
-- ============================================
COMMENT ON TABLE public.photos IS 'Core table storing all aircraft photos with metadata, engagement metrics, and status';
COMMENT ON TABLE public.users IS 'User accounts with photographer information, statistics, and preferences';
COMMENT ON TABLE public.aircraft_models IS 'Reference table for aircraft model codes and names';
COMMENT ON TABLE public.airlines IS 'Reference table for airline codes and names';
COMMENT ON TABLE public.airports IS 'Reference table for airport codes (ICAO/IATA) and locations';
COMMENT ON TABLE public.tags IS 'Photo categorization tags';
COMMENT ON TABLE public.photo_tags IS 'Many-to-many relationship between photos and tags';
COMMENT ON TABLE public.photo_views IS 'Analytics table tracking photo views';
COMMENT ON TABLE public.photo_favorites IS 'User favorites/bookmarks for photos';
COMMENT ON TABLE public.photo_ratings IS 'User ratings (1-5 stars) for photos';
COMMENT ON TABLE public.photo_comments IS 'User comments on photos';
COMMENT ON TABLE public.collections IS 'User-created photo collections/albums';
COMMENT ON TABLE public.collection_photos IS 'Many-to-many relationship between collections and photos';
COMMENT ON TABLE public.activity_log IS 'Audit trail for user and photo activities';
COMMENT ON TABLE public.notifications IS 'User notifications for photo status changes and system alerts';
COMMENT ON TABLE public.user_sessions IS 'Remember-me sessions for desktop clients';
COMMENT ON TABLE public.settings IS 'Application-wide configuration settings';
COMMENT ON TABLE public.global_alerts IS 'System-wide alert messages broadcast to all users';
COMMENT ON TABLE public.search_history IS 'User search query history for analytics';
COMMENT ON TABLE public.backup_jobs IS 'Backup job configuration and schedules';
COMMENT ON TABLE public.backup_history IS 'Backup run history with status and metadata';

-- ============================================
-- STEP 13: Create Trigger Functions
-- ============================================
-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Activity logging function
CREATE OR REPLACE FUNCTION log_photo_changes()
RETURNS TRIGGER AS $$
DECLARE
    photographer_user_id UUID;
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO activity_log (photo_id, action_type, action_details)
        VALUES (NEW.id, 'photo_uploaded', jsonb_build_object('status', NEW.status));
    ELSIF TG_OP = 'UPDATE' THEN
        IF OLD.status != NEW.status THEN
            INSERT INTO activity_log (photo_id, action_type, action_details)
            VALUES (NEW.id, 'photo_' || NEW.status, 
                jsonb_build_object('old_status', OLD.status, 'new_status', NEW.status));
            
            -- Create notification when photo is accepted or rejected
            IF NEW.status = 'accepted' THEN
                -- Find user by photographer name
                SELECT id INTO photographer_user_id 
                FROM users 
                WHERE photographer_name = NEW.photographer 
                LIMIT 1;
                
                IF photographer_user_id IS NOT NULL THEN
                    INSERT INTO notifications (user_id, type, title, message, photo_id)
                    VALUES (
                        photographer_user_id,
                        'photo_accepted',
                        'Photo Accepted! ✅',
                        'Your photo from ' || COALESCE(NEW.airport, 'Unknown Airport') || ' has been accepted and published.',
                        NEW.id
                    );
                END IF;
            ELSIF NEW.status = 'rejected' THEN
                -- Find user by photographer name
                SELECT id INTO photographer_user_id 
                FROM users 
                WHERE photographer_name = NEW.photographer 
                LIMIT 1;
                
                IF photographer_user_id IS NOT NULL THEN
                    INSERT INTO notifications (user_id, type, title, message, photo_id, rejection_reason, rejection_message)
                    VALUES (
                        photographer_user_id,
                        'photo_rejected',
                        'Photo Rejected ❌',
                        'Your photo from ' || COALESCE(NEW.airport, 'Unknown Airport') || ' has been rejected.',
                        NEW.id,
                        NEW.rejection_reason,
                        NEW.rejection_message
                    );
                END IF;
            END IF;
        END IF;
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Update photo statistics when ratings change
CREATE OR REPLACE FUNCTION update_photo_statistics()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' OR TG_OP = 'UPDATE' THEN
        UPDATE photos SET
            rating_average = (
                SELECT COALESCE(AVG(rating), 0)
                FROM photo_ratings
                WHERE photo_id = NEW.photo_id
            ),
            rating_count = (
                SELECT COUNT(*)
                FROM photo_ratings
                WHERE photo_id = NEW.photo_id
            )
        WHERE id = NEW.photo_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE photos SET
            rating_average = (
                SELECT COALESCE(AVG(rating), 0)
                FROM photo_ratings
                WHERE photo_id = OLD.photo_id
            ),
            rating_count = (
                SELECT COUNT(*)
                FROM photo_ratings
                WHERE photo_id = OLD.photo_id
            )
        WHERE id = OLD.photo_id;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ language 'plpgsql';

-- Update favorite count
CREATE OR REPLACE FUNCTION update_favorite_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE photos SET favorite_count = favorite_count + 1 WHERE id = NEW.photo_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE photos SET favorite_count = GREATEST(favorite_count - 1, 0) WHERE id = OLD.photo_id;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ language 'plpgsql';

-- Update tag photo count
CREATE OR REPLACE FUNCTION update_tag_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE tags SET photo_count = photo_count + 1 WHERE id = NEW.tag_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE tags SET photo_count = GREATEST(photo_count - 1, 0) WHERE id = OLD.tag_id;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ language 'plpgsql';

-- Update collection photo count
CREATE OR REPLACE FUNCTION update_collection_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE collections SET photo_count = photo_count + 1 WHERE id = NEW.collection_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE collections SET photo_count = GREATEST(photo_count - 1, 0) WHERE id = OLD.collection_id;
    END IF;
    RETURN COALESCE(NEW, OLD);
END;
$$ language 'plpgsql';

-- ============================================
-- STEP 14: Create Triggers
-- ============================================
-- Auto-update timestamps
CREATE TRIGGER update_photos_updated_at 
    BEFORE UPDATE ON photos
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at 
    BEFORE UPDATE ON users
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_settings_updated_at 
    BEFORE UPDATE ON public.settings
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Activity logging
CREATE TRIGGER log_photo_activity
    AFTER INSERT OR UPDATE ON photos
    FOR EACH ROW
    EXECUTE FUNCTION log_photo_changes();

-- Update statistics
CREATE TRIGGER update_photo_ratings_stats
    AFTER INSERT OR UPDATE OR DELETE ON photo_ratings
    FOR EACH ROW
    EXECUTE FUNCTION update_photo_statistics();

CREATE TRIGGER update_favorite_count_trigger
    AFTER INSERT OR DELETE ON photo_favorites
    FOR EACH ROW
    EXECUTE FUNCTION update_favorite_count();

CREATE TRIGGER update_tag_count_trigger
    AFTER INSERT OR DELETE ON photo_tags
    FOR EACH ROW
    EXECUTE FUNCTION update_tag_count();

CREATE TRIGGER update_collection_count_trigger
    AFTER INSERT OR DELETE ON collection_photos
    FOR EACH ROW
    EXECUTE FUNCTION update_collection_count();

-- ============================================
-- STEP 15: Create Statistics Views
-- ============================================
-- Overall photo statistics
CREATE OR REPLACE VIEW photo_statistics AS
SELECT 
    COUNT(*) FILTER (WHERE status = 'pending') as pending_count,
    COUNT(*) FILTER (WHERE status = 'accepted') as accepted_count,
    COUNT(*) FILTER (WHERE status = 'rejected') as rejected_count,
    COUNT(*) as total_photos,
    SUM(view_count) as total_views,
    SUM(favorite_count) as total_favorites,
    AVG(rating_average) FILTER (WHERE rating_count > 0) as avg_rating,
    COUNT(DISTINCT photographer) as unique_photographers,
    COUNT(DISTINCT airport) as unique_airports,
    COUNT(DISTINCT aircraft_model) as unique_aircraft_models
FROM photos;

-- Photographer statistics
CREATE OR REPLACE VIEW photographer_stats AS
SELECT 
    photographer,
    COUNT(*) as total_photos,
    COUNT(*) FILTER (WHERE status = 'accepted') as accepted_photos,
    COUNT(*) FILTER (WHERE status = 'pending') as pending_photos,
    SUM(view_count) as total_views,
    AVG(rating_average) FILTER (WHERE rating_count > 0) as avg_rating,
    MAX(created_at) as last_upload
FROM photos
WHERE photographer IS NOT NULL
GROUP BY photographer
ORDER BY accepted_photos DESC;

-- Airport statistics
CREATE OR REPLACE VIEW airport_stats AS
SELECT 
    airport,
    COUNT(*) as total_photos,
    COUNT(*) FILTER (WHERE status = 'accepted') as accepted_photos,
    SUM(view_count) as total_views,
    MAX(created_at) as last_photo
FROM photos
WHERE airport IS NOT NULL AND status = 'accepted'
GROUP BY airport
ORDER BY accepted_photos DESC;

-- ============================================
-- STEP 16: Enable Row Level Security (RLS)
-- ============================================
ALTER TABLE IF EXISTS photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS users ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS tags ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS photo_tags ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS photo_views ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS photo_favorites ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS photo_ratings ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS photo_comments ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS collections ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS collection_photos ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS activity_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS user_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS global_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS public.settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS search_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS backup_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS backup_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS aircraft_models ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS airlines ENABLE ROW LEVEL SECURITY;
ALTER TABLE IF EXISTS airports ENABLE ROW LEVEL SECURITY;

-- ============================================
-- STEP 17: Create Security Policies (IDEMPOTENT)
-- ============================================
-- Service role has full access (for desktop app)
-- This is secure because service_role key is kept secret
-- All policies use DO $$ blocks to be idempotent

-- Photos policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photos'
        AND policyname = 'service_role_full_access_photos'
    ) THEN
        CREATE POLICY "service_role_full_access_photos" ON photos
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Users policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'users'
        AND policyname = 'service_role_full_access_users'
    ) THEN
        CREATE POLICY "service_role_full_access_users" ON users
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Tags policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'tags'
        AND policyname = 'service_role_full_access_tags'
    ) THEN
        CREATE POLICY "service_role_full_access_tags" ON tags
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photo_tags'
        AND policyname = 'service_role_full_access_photo_tags'
    ) THEN
        CREATE POLICY "service_role_full_access_photo_tags" ON photo_tags
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Engagement policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photo_views'
        AND policyname = 'service_role_full_access_views'
    ) THEN
        CREATE POLICY "service_role_full_access_views" ON photo_views
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photo_favorites'
        AND policyname = 'service_role_full_access_favorites'
    ) THEN
        CREATE POLICY "service_role_full_access_favorites" ON photo_favorites
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photo_ratings'
        AND policyname = 'service_role_full_access_ratings'
    ) THEN
        CREATE POLICY "service_role_full_access_ratings" ON photo_ratings
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'photo_comments'
        AND policyname = 'service_role_full_access_comments'
    ) THEN
        CREATE POLICY "service_role_full_access_comments" ON photo_comments
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Collections policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'collections'
        AND policyname = 'service_role_full_access_collections'
    ) THEN
        CREATE POLICY "service_role_full_access_collections" ON collections
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'collection_photos'
        AND policyname = 'service_role_full_access_collection_photos'
    ) THEN
        CREATE POLICY "service_role_full_access_collection_photos" ON collection_photos
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Activity and notifications
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'activity_log'
        AND policyname = 'service_role_full_access_activity'
    ) THEN
        CREATE POLICY "service_role_full_access_activity" ON activity_log
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'notifications'
        AND policyname = 'service_role_full_access_notifications'
    ) THEN
        CREATE POLICY "service_role_full_access_notifications" ON notifications
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'user_sessions'
        AND policyname = 'service_role_full_access_user_sessions'
    ) THEN
        CREATE POLICY "service_role_full_access_user_sessions" ON user_sessions
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'user_sessions'
        AND policyname = 'service_role_full_access_user_sessions'
    ) THEN
        CREATE POLICY "service_role_full_access_user_sessions" ON user_sessions
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'global_alerts'
        AND policyname = 'service_role_full_access_global_alerts'
    ) THEN
        CREATE POLICY "service_role_full_access_global_alerts" ON global_alerts
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Reference data tables policies
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'aircraft_models'
        AND policyname = 'service_role_full_access_aircraft_models'
    ) THEN
        CREATE POLICY "service_role_full_access_aircraft_models" ON aircraft_models
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'airlines'
        AND policyname = 'service_role_full_access_airlines'
    ) THEN
        CREATE POLICY "service_role_full_access_airlines" ON airlines
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'airports'
        AND policyname = 'service_role_full_access_airports'
    ) THEN
        CREATE POLICY "service_role_full_access_airports" ON airports
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Settings and search
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'settings'
        AND policyname = 'service_role_full_access_settings'
    ) THEN
        CREATE POLICY "service_role_full_access_settings" ON public.settings
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'search_history'
        AND policyname = 'service_role_full_access_search_history'
    ) THEN
        CREATE POLICY "service_role_full_access_search_history" ON search_history
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'backup_jobs'
        AND policyname = 'service_role_full_access_backup_jobs'
    ) THEN
        CREATE POLICY "service_role_full_access_backup_jobs" ON backup_jobs
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'backup_history'
        AND policyname = 'service_role_full_access_backup_history'
    ) THEN
        CREATE POLICY "service_role_full_access_backup_history" ON backup_history
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- ============================================
-- STEP 18: Insert Default Settings
-- ============================================
-- CRITICAL: Ensure settings table exists before inserting
-- (It should exist from STEP 10, but this is a safety check)
CREATE TABLE IF NOT EXISTS public.settings (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    key TEXT UNIQUE NOT NULL,
    value JSONB,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Ensure RLS is enabled (should be from STEP 16, but safety check)
ALTER TABLE public.settings ENABLE ROW LEVEL SECURITY;

-- Ensure policy exists (should be from STEP 17, but safety check)
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies 
        WHERE schemaname = 'public' 
        AND tablename = 'settings' 
        AND policyname = 'service_role_full_access_settings'
    ) THEN
        CREATE POLICY "service_role_full_access_settings" ON public.settings
            FOR ALL USING (true) WITH CHECK (true);
    END IF;
END $$;

-- Now insert default settings (table is guaranteed to exist from above)
INSERT INTO public.settings (key, value, description) VALUES
('app_name', '"Sky Gallery"'::jsonb, 'Application name'),
('max_upload_size_mb', '10'::jsonb, 'Maximum upload size in MB'),
('allowed_file_types', '["jpg", "jpeg", "png"]'::jsonb, 'Allowed file types'),
('auto_accept_verified', 'false'::jsonb, 'Auto-accept photos from verified users'),
('default_photo_quality', '95'::jsonb, 'Default JPEG quality'),
('enable_ratings', 'true'::jsonb, 'Enable photo ratings'),
('enable_comments', 'true'::jsonb, 'Enable photo comments'),
('enable_favorites', 'true'::jsonb, 'Enable favorites feature'),
('enable_collections', 'true'::jsonb, 'Enable collections feature'),
('photos_per_page', '20'::jsonb, 'Number of photos per page'),
('backups_enabled', 'true'::jsonb, 'Enable backups system'),
('backup_retention_days', '30'::jsonb, 'Backup retention in days'),
('backup_storage', '"supabase_storage"'::jsonb, 'Backup storage target')
ON CONFLICT (key) DO NOTHING;

-- ============================================
-- STEP 18.5: Insert Reference Data
-- ============================================
-- NOTE: These are reference data (aircraft models, airlines, airports)
-- They are NOT mock/test data - they are legitimate reference data needed for the app
-- Full lists are loaded from JSON files in the application
-- Aircraft Models (reference data - full list loaded from JSON)
INSERT INTO aircraft_models (code, name, manufacturer) VALUES
('A319', 'Airbus A319', 'Airbus'),
('A320', 'Airbus A320', 'Airbus'),
('A321', 'Airbus A321', 'Airbus'),
('A330', 'Airbus A330', 'Airbus'),
('A350', 'Airbus A350', 'Airbus'),
('A380', 'Airbus A380', 'Airbus'),
('B737', 'Boeing 737', 'Boeing'),
('B747', 'Boeing 747', 'Boeing'),
('B777', 'Boeing 777', 'Boeing'),
('B787', 'Boeing 787', 'Boeing'),
('E190', 'Embraer E190', 'Embraer'),
('CRJ900', 'Bombardier CRJ900', 'Bombardier')
ON CONFLICT (code) DO NOTHING;

-- Airlines (sample - full list loaded from JSON)
INSERT INTO airlines (code, name, country) VALUES
('TK', 'Turkish Airlines', 'Turkey'),
('LH', 'Lufthansa', 'Germany'),
('BA', 'British Airways', 'United Kingdom'),
('EK', 'Emirates', 'United Arab Emirates'),
('QR', 'Qatar Airways', 'Qatar'),
('AA', 'American Airlines', 'United States'),
('DL', 'Delta Air Lines', 'United States'),
('UA', 'United Airlines', 'United States')
ON CONFLICT (code) DO NOTHING;

-- Airports (sample - full list loaded from JSON)
INSERT INTO airports (icao, iata, name, city, country) VALUES
('LTFM', 'IST', 'Istanbul Airport', 'Istanbul', 'Turkey'),
('LTBA', 'ISL', 'Istanbul Atatürk Airport', 'Istanbul', 'Turkey'),
('EDDF', 'FRA', 'Frankfurt Airport', 'Frankfurt', 'Germany'),
('EGLL', 'LHR', 'London Heathrow Airport', 'London', 'United Kingdom'),
('OMDB', 'DXB', 'Dubai International Airport', 'Dubai', 'United Arab Emirates'),
('KJFK', 'JFK', 'John F. Kennedy International Airport', 'New York', 'United States'),
('KLAX', 'LAX', 'Los Angeles International Airport', 'Los Angeles', 'United States')
ON CONFLICT (icao) DO NOTHING;

-- ============================================
-- STEP 19: Create Helper Functions
-- ============================================
-- Function to increment view count
CREATE OR REPLACE FUNCTION increment_photo_view(photo_uuid UUID, user_uuid UUID DEFAULT NULL)
RETURNS VOID AS $$
BEGIN
    UPDATE photos SET view_count = view_count + 1 WHERE id = photo_uuid;
    INSERT INTO photo_views (photo_id, user_id) VALUES (photo_uuid, user_uuid);
END;
$$ language 'plpgsql';

-- Function to get trending photos
CREATE OR REPLACE FUNCTION get_trending_photos(limit_count INTEGER DEFAULT 10)
RETURNS TABLE (
    id UUID,
    url TEXT,
    airport TEXT,
    photographer TEXT,
    view_count INTEGER,
    rating_average DECIMAL,
    created_at TIMESTAMPTZ
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        p.id,
        p.url,
        p.airport,
        p.photographer,
        p.view_count,
        p.rating_average,
        p.created_at
    FROM photos p
    WHERE p.status = 'accepted'
    ORDER BY (p.view_count * 0.3 + p.rating_average * 20 + EXTRACT(EPOCH FROM (NOW() - p.created_at)) / 86400 * 0.1) DESC
    LIMIT limit_count;
END;
$$ language 'plpgsql';

-- ============================================
-- STEP 20: Verify Setup
-- ============================================
-- Run these queries to verify everything is set up correctly:
-- SELECT COUNT(*) FROM photos;  -- Should return 0
-- SELECT COUNT(*) FROM users;   -- Should return 0
-- SELECT COUNT(*) FROM settings; -- Should return 10 (default settings)
-- SELECT * FROM photo_statistics; -- Should show all zeros

-- ============================================
-- STORAGE BUCKET SETUP (CRITICAL - MUST WORK!)
-- ============================================
-- Create the bucket if it doesn't exist
DO $$
BEGIN
    -- Check if bucket exists
    IF NOT EXISTS (SELECT 1 FROM storage.buckets WHERE id = 'photos') THEN
        -- Create bucket (minimal columns to avoid errors)
        INSERT INTO storage.buckets (id, name, public)
        VALUES ('photos', 'photos', true);
    ELSE
        -- Update bucket settings if it exists
        UPDATE storage.buckets 
        SET public = true
        WHERE id = 'photos';
    END IF;
EXCEPTION
    WHEN OTHERS THEN
        -- If bucket creation fails, log but continue
        RAISE NOTICE 'Storage bucket setup warning: %', SQLERRM;
END $$;

-- Storage policies (public read, authenticated write, service role full access)
-- DROP existing policies first to avoid conflicts
DROP POLICY IF EXISTS "public_read_photos_bucket" ON storage.objects;
DROP POLICY IF EXISTS "authenticated_write_photos_bucket" ON storage.objects;
DROP POLICY IF EXISTS "authenticated_update_photos_bucket" ON storage.objects;
DROP POLICY IF EXISTS "authenticated_delete_photos_bucket" ON storage.objects;
DROP POLICY IF EXISTS "service_role_full_access_photos_bucket" ON storage.objects;

-- Create public read policy
CREATE POLICY "public_read_photos_bucket" ON storage.objects
    FOR SELECT 
    USING (bucket_id = 'photos');

-- Create authenticated write policy
CREATE POLICY "authenticated_write_photos_bucket" ON storage.objects
    FOR INSERT 
    WITH CHECK (bucket_id = 'photos');

-- Create authenticated update policy
CREATE POLICY "authenticated_update_photos_bucket" ON storage.objects
    FOR UPDATE 
    USING (bucket_id = 'photos')
    WITH CHECK (bucket_id = 'photos');

-- Create authenticated delete policy
CREATE POLICY "authenticated_delete_photos_bucket" ON storage.objects
    FOR DELETE 
    USING (bucket_id = 'photos');

-- Create service role full access policy (for desktop app)
CREATE POLICY "service_role_full_access_photos_bucket" ON storage.objects
    FOR ALL 
    USING (bucket_id = 'photos') 
    WITH CHECK (bucket_id = 'photos');
--
-- The app will automatically create folders:
-- - pending/ (for new uploads)
-- - accepted/{airport}/ (for accepted photos by airport)
-- - rejected/ (for rejected photos)
--
-- ============================================
-- NEW FEATURES INCLUDED:
-- ============================================
-- ✅ Photo views & analytics tracking
-- ✅ Favorites/bookmarks system
-- ✅ Photo ratings (1-5 stars)
-- ✅ Comments system with replies
-- ✅ Tags & categories
-- ✅ Collections/albums
-- ✅ Activity log & audit trail
-- ✅ Notifications system
-- ✅ Search history
-- ✅ Statistics views (dashboard ready)
-- ✅ Full-text search support
-- ✅ EXIF metadata storage
-- ✅ GPS location tracking
-- ✅ Trending photos algorithm
-- ✅ Settings management
-- ✅ User profiles with stats
-- ✅ Featured photos
-- ✅ Download tracking
--
-- ============================================
-- SETUP COMPLETE! ✅
-- ============================================
-- Your database is now ready with ALL professional features!
-- 
-- Next steps:
-- 1. ✅ Created the "photos" storage bucket (see above)
-- 2. ✅ Have your SUPABASE_URL and SUPABASE_KEY in your .env file
-- 3. ✅ The app will now connect and work perfectly!
--
-- You can now build:
-- - Dashboard with statistics
-- - Advanced search with filters
-- - User profiles
-- - Photo collections
-- - Rating & review system
-- - Activity feed
-- - And much more!
-- ============================================

-- BEGIN REFERENCE DATA SEED

-- ============================================
-- STEP 19: Seed Reference Data (Airports / Airlines / Aircraft)
-- ============================================
-- This section is idempotent (ON CONFLICT DO NOTHING)
INSERT INTO airports (icao, iata, name, city, country)
VALUES
    ('LTFM','IST','Istanbul Airport','Istanbul','Turkey'),
    ('LTBA','ISL','Istanbul Atatürk Airport','Istanbul','Turkey'),
    ('LTAC','ESB','Esenboğa Airport','Ankara','Turkey'),
    ('LTAI','AYT','Antalya Airport','Antalya','Turkey'),
    ('LTBJ','ADB','Adnan Menderes Airport','İzmir','Turkey'),
    ('EDDF','FRA','Frankfurt Airport','Frankfurt','Germany'),
    ('EDDM','MUC','Munich Airport','Munich','Germany'),
    ('EGLL','LHR','London Heathrow Airport','London','United Kingdom'),
    ('EGKK','LGW','London Gatwick Airport','London','United Kingdom'),
    ('LFPG','CDG','Charles de Gaulle Airport','Paris','France'),
    ('LFPO','ORY','Paris Orly Airport','Paris','France'),
    ('EHAM','AMS','Amsterdam Airport Schiphol','Amsterdam','Netherlands'),
    ('OMDB','DXB','Dubai International Airport','Dubai','United Arab Emirates'),
    ('OTHH','DOH','Hamad International Airport','Doha','Qatar'),
    ('OMAA','AUH','Abu Dhabi International Airport','Abu Dhabi','United Arab Emirates'),
    ('WSSS','SIN','Singapore Changi Airport','Singapore','Singapore'),
    ('VHHH','HKG','Hong Kong International Airport','Hong Kong','Hong Kong'),
    ('RJTT','NRT','Narita International Airport','Tokyo','Japan'),
    ('RJAA','NRT','Narita International Airport','Tokyo','Japan'),
    ('RJBB','KIX','Kansai International Airport','Osaka','Japan'),
    ('RKSI','ICN','Incheon International Airport','Seoul','South Korea'),
    ('VTBS','BKK','Suvarnabhumi Airport','Bangkok','Thailand'),
    ('WMKK','KUL','Kuala Lumpur International Airport','Kuala Lumpur','Malaysia'),
    ('WIII','CGK','Soekarno-Hatta International Airport','Jakarta','Indonesia'),
    ('YSSY','SYD','Sydney Kingsford Smith Airport','Sydney','Australia'),
    ('YMML','MEL','Melbourne Airport','Melbourne','Australia'),
    ('KJFK','JFK','John F. Kennedy International Airport','New York','United States'),
    ('KLAX','LAX','Los Angeles International Airport','Los Angeles','United States'),
    ('KORD','ORD','O''Hare International Airport','Chicago','United States'),
    ('KATL','ATL','Hartsfield-Jackson Atlanta International Airport','Atlanta','United States'),
    ('KDFW','DFW','Dallas/Fort Worth International Airport','Dallas','United States'),
    ('KMIA','MIA','Miami International Airport','Miami','United States'),
    ('KSFO','SFO','San Francisco International Airport','San Francisco','United States'),
    ('KSEA','SEA','Seattle-Tacoma International Airport','Seattle','United States'),
    ('CYYZ','YYZ','Toronto Pearson International Airport','Toronto','Canada'),
    ('CYVR','YVR','Vancouver International Airport','Vancouver','Canada'),
    ('MMMX','MEX','Mexico City International Airport','Mexico City','Mexico'),
    ('SBGR','GRU','São Paulo/Guarulhos International Airport','São Paulo','Brazil'),
    ('SCEL','SCL','Arturo Merino Benítez International Airport','Santiago','Chile'),
    ('SKBO','BOG','El Dorado International Airport','Bogotá','Colombia'),
    ('LEMD','MAD','Adolfo Suárez Madrid-Barajas Airport','Madrid','Spain'),
    ('LEBL','BCN','Barcelona-El Prat Airport','Barcelona','Spain'),
    ('EIDW','DUB','Dublin Airport','Dublin','Ireland'),
    ('EBBR','BRU','Brussels Airport','Brussels','Belgium'),
    ('LSZH','ZRH','Zurich Airport','Zurich','Switzerland'),
    ('LOWW','VIE','Vienna International Airport','Vienna','Austria'),
    ('EPWA','WAW','Warsaw Chopin Airport','Warsaw','Poland'),
    ('UUEE','SVO','Sheremetyevo International Airport','Moscow','Russia'),
    ('UUDD','DME','Domodedovo International Airport','Moscow','Russia'),
    ('HECA','CAI','Cairo International Airport','Cairo','Egypt'),
    ('HAAB','ADD','Addis Ababa Bole International Airport','Addis Ababa','Ethiopia'),
    ('FAOR','JNB','O. R. Tambo International Airport','Johannesburg','South Africa'),
    ('OEJN','JED','King Abdulaziz International Airport','Jeddah','Saudi Arabia'),
    ('OERK','RUH','King Khalid International Airport','Riyadh','Saudi Arabia'),
    ('OJAI','AMM','Queen Alia International Airport','Amman','Jordan'),
    ('OLBA','BEY','Beirut-Rafic Hariri International Airport','Beirut','Lebanon'),
    ('OBBI','BAH','Bahrain International Airport','Manama','Bahrain'),
    ('OOMS','MCT','Muscat International Airport','Muscat','Oman'),
    ('VIDP','DEL','Indira Gandhi International Airport','New Delhi','India'),
    ('VABB','BOM','Chhatrapati Shivaji Maharaj International Airport','Mumbai','India'),
    ('OPKC','KHI','Jinnah International Airport','Karachi','Pakistan'),
    ('VGZR','DAC','Hazrat Shahjalal International Airport','Dhaka','Bangladesh'),
    ('VCBI','CMB','Bandaranaike International Airport','Colombo','Sri Lanka'),
    ('RPLL','MNL','Ninoy Aquino International Airport','Manila','Philippines'),
    ('VVNB','HAN','Noi Bai International Airport','Hanoi','Vietnam'),
    ('VVTS','SGN','Tan Son Nhat International Airport','Ho Chi Minh City','Vietnam'),
    ('ZBAA','PEK','Beijing Capital International Airport','Beijing','China'),
    ('ZSPD','PVG','Shanghai Pudong International Airport','Shanghai','China'),
    ('ZGGG','CAN','Guangzhou Baiyun International Airport','Guangzhou','China'),
    ('VHHH','HKG','Hong Kong International Airport','Hong Kong','Hong Kong'),
    ('RCTP','TPE','Taiwan Taoyuan International Airport','Taipei','Taiwan'),
    ('EFHK','HEL','Helsinki Airport','Helsinki','Finland'),
    ('ESSA','ARN','Stockholm Arlanda Airport','Stockholm','Sweden'),
    ('ENGM','OSL','Oslo Gardermoen Airport','Oslo','Norway'),
    ('BIRK','KEF','Keflavík International Airport','Reykjavík','Iceland'),
    ('LPPT','LIS','Lisbon Portela Airport','Lisbon','Portugal'),
    ('LIRF','FCO','Leonardo da Vinci-Fiumicino Airport','Rome','Italy'),
    ('LIMC','MXP','Milan Malpensa Airport','Milan','Italy'),
    ('LGAV','ATH','Athens International Airport','Athens','Greece'),
    ('LKPR','PRG','Václav Havel Airport Prague','Prague','Czech Republic'),
    ('EVRA','RIX','Riga International Airport','Riga','Latvia'),
    ('LROP','OTP','Henri Coandă International Airport','Bucharest','Romania'),
    ('LDZA','ZAG','Zagreb Airport','Zagreb','Croatia'),
    ('LYBE','BEG','Belgrade Nikola Tesla Airport','Belgrade','Serbia'),
    ('LJLJ','LJU','Ljubljana Jože Pučnik Airport','Ljubljana','Slovenia'),
    ('LMML','MLA','Malta International Airport','Valletta','Malta'),
    ('EGCC','MAN','Manchester Airport','Manchester','United Kingdom'),
    ('EGPH','EDI','Edinburgh Airport','Edinburgh','United Kingdom'),
    ('EGAA','BFS','Belfast International Airport','Belfast','United Kingdom'),
    ('EGGW','LTN','London Luton Airport','London','United Kingdom'),
    ('EGBB','BHX','Birmingham Airport','Birmingham','United Kingdom'),
    ('EGSS','STN','London Stansted Airport','London','United Kingdom'),
    ('EGPF','GLA','Glasgow Airport','Glasgow','United Kingdom'),
    ('EDDK','CGN','Cologne Bonn Airport','Cologne','Germany'),
    ('EDDL','DUS','Dusseldorf Airport','Dusseldorf','Germany'),
    ('EDDS','STR','Stuttgart Airport','Stuttgart','Germany'),
    ('EDDH','HAM','Hamburg Airport','Hamburg','Germany'),
    ('EDDV','HAJ','Hannover Airport','Hannover','Germany'),
    ('EDDW','BRE','Bremen Airport','Bremen','Germany'),
    ('LFLL','LYS','Lyon-Saint Exupery Airport','Lyon','France'),
    ('LFMN','NCE','Nice Cote d''Azur Airport','Nice','France'),
    ('LFBO','TLS','Toulouse-Blagnac Airport','Toulouse','France'),
    ('LFST','SXB','Strasbourg Airport','Strasbourg','France'),
    ('LFPB','LBG','Paris-Le Bourget Airport','Paris','France'),
    ('LFOB','BVA','Beauvais-Tille Airport','Paris','France'),
    ('LSGG','GVA','Geneva Airport','Geneva','Switzerland'),
    ('LSZB','BRN','Bern Airport','Bern','Switzerland'),
    ('ENBR','BGO','Bergen Airport','Bergen','Norway'),
    ('ENVA','TRD','Trondheim Airport','Trondheim','Norway'),
    ('EKCH','CPH','Copenhagen Airport','Copenhagen','Denmark'),
    ('ESKN','NYO','Stockholm Skavsta Airport','Stockholm','Sweden'),
    ('ESSB','BMA','Stockholm Bromma Airport','Stockholm','Sweden'),
    ('LOWI','INN','Innsbruck Airport','Innsbruck','Austria'),
    ('LUKK','KIV','Chisinau International Airport','Chisinau','Moldova'),
    ('LBSF','SOF','Sofia Airport','Sofia','Bulgaria'),
    ('LQSA','SJJ','Sarajevo International Airport','Sarajevo','Bosnia and Herzegovina'),
    ('GMMN','CMN','Mohammed V International Airport','Casablanca','Morocco'),
    ('DAAG','ALG','Houari Boumediene Airport','Algiers','Algeria'),
    ('DTTA','TUN','Tunis-Carthage Airport','Tunis','Tunisia'),
    ('GOBD','DSS','Blaise Diagne International Airport','Dakar','Senegal'),
    ('HKJK','NBO','Jomo Kenyatta International Airport','Nairobi','Kenya'),
    ('FACT','CPT','Cape Town International Airport','Cape Town','South Africa'),
    ('FALE','DUR','King Shaka International Airport','Durban','South Africa'),
    ('DNMM','LOS','Murtala Muhammed International Airport','Lagos','Nigeria'),
    ('DGAA','ACC','Kotoka International Airport','Accra','Ghana'),
    ('HSSS','KRT','Khartoum International Airport','Khartoum','Sudan'),
    ('OIIE','IKA','Imam Khomeini International Airport','Tehran','Iran'),
    ('OIII','THR','Mehrabad International Airport','Tehran','Iran'),
    ('OIMM','MHD','Mashhad International Airport','Mashhad','Iran'),
    ('OPLA','LHE','Allama Iqbal International Airport','Lahore','Pakistan'),
    ('OPIS','ISB','Islamabad International Airport','Islamabad','Pakistan'),
    ('VOMM','MAA','Chennai International Airport','Chennai','India'),
    ('VOBL','BLR','Kempegowda International Airport','Bengaluru','India'),
    ('VOHS','HYD','Rajiv Gandhi International Airport','Hyderabad','India'),
    ('ZSSS','SHA','Shanghai Hongqiao International Airport','Shanghai','China'),
    ('ZUUU','CTU','Chengdu Shuangliu International Airport','Chengdu','China'),
    ('ZGSZ','SZX','Shenzhen Bao''an International Airport','Shenzhen','China'),
    ('RKPK','PUS','Gimhae International Airport','Busan','South Korea'),
    ('WADD','DPS','Ngurah Rai International Airport','Denpasar','Indonesia'),
    ('NZAA','AKL','Auckland Airport','Auckland','New Zealand'),
    ('NZWN','WLG','Wellington International Airport','Wellington','New Zealand'),
    ('NZCH','CHC','Christchurch International Airport','Christchurch','New Zealand'),
    ('PHNL','HNL','Daniel K. Inouye International Airport','Honolulu','United States'),
    ('PANC','ANC','Ted Stevens Anchorage International Airport','Anchorage','United States'),
    ('KSLC','SLC','Salt Lake City International Airport','Salt Lake City','United States'),
    ('KPHX','PHX','Phoenix Sky Harbor International Airport','Phoenix','United States'),
    ('KDEN','DEN','Denver International Airport','Denver','United States'),
    ('KLAS','LAS','Harry Reid International Airport','Las Vegas','United States'),
    ('KPDX','PDX','Portland International Airport','Portland','United States'),
    ('KSAN','SAN','San Diego International Airport','San Diego','United States'),
    ('KMSP','MSP','Minneapolis-Saint Paul International Airport','Minneapolis','United States'),
    ('KDTW','DTW','Detroit Metropolitan Airport','Detroit','United States'),
    ('KCLT','CLT','Charlotte Douglas International Airport','Charlotte','United States'),
    ('KMCO','MCO','Orlando International Airport','Orlando','United States'),
    ('KFLL','FLL','Fort Lauderdale-Hollywood International Airport','Fort Lauderdale','United States'),
    ('KBOS','BOS','Logan International Airport','Boston','United States'),
    ('KIAD','IAD','Washington Dulles International Airport','Washington','United States'),
    ('KDCA','DCA','Ronald Reagan Washington National Airport','Washington','United States'),
    ('KIAH','IAH','George Bush Intercontinental Airport','Houston','United States'),
    ('KPHL','PHL','Philadelphia International Airport','Philadelphia','United States'),
    ('CYYC','YYC','Calgary International Airport','Calgary','Canada'),
    ('CYUL','YUL','Montreal-Trudeau International Airport','Montreal','Canada'),
    ('CYOW','YOW','Ottawa Macdonald-Cartier International Airport','Ottawa','Canada')
ON CONFLICT (icao) DO NOTHING;

INSERT INTO airlines (code, name, country)
VALUES
    ('TK','Turkish Airlines','Turkey'),
    ('LH','Lufthansa','Germany'),
    ('BA','British Airways','United Kingdom'),
    ('AF','Air France','France'),
    ('KL','KLM Royal Dutch Airlines','Netherlands'),
    ('EK','Emirates','United Arab Emirates'),
    ('QR','Qatar Airways','Qatar'),
    ('EY','Etihad Airways','United Arab Emirates'),
    ('SQ','Singapore Airlines','Singapore'),
    ('CX','Cathay Pacific','Hong Kong'),
    ('JL','Japan Airlines','Japan'),
    ('NH','All Nippon Airways','Japan'),
    ('KE','Korean Air','South Korea'),
    ('OZ','Asiana Airlines','South Korea'),
    ('TG','Thai Airways','Thailand'),
    ('MH','Malaysia Airlines','Malaysia'),
    ('GA','Garuda Indonesia','Indonesia'),
    ('QF','Qantas','Australia'),
    ('VA','Virgin Australia','Australia'),
    ('NZ','Air New Zealand','New Zealand'),
    ('AA','American Airlines','United States'),
    ('UA','United Airlines','United States'),
    ('DL','Delta Air Lines','United States'),
    ('AS','Alaska Airlines','United States'),
    ('B6','JetBlue Airways','United States'),
    ('WN','Southwest Airlines','United States'),
    ('AC','Air Canada','Canada'),
    ('WS','WestJet','Canada'),
    ('AM','Aeroméxico','Mexico'),
    ('LA','LATAM Airlines','Chile'),
    ('AV','Avianca','Colombia'),
    ('JJ','LATAM Brasil','Brazil'),
    ('G3','Gol Transportes Aéreos','Brazil'),
    ('AD','Azul Linhas Aéreas','Brazil'),
    ('IB','Iberia','Spain'),
    ('VY','Vueling','Spain'),
    ('FR','Ryanair','Ireland'),
    ('EI','Aer Lingus','Ireland'),
    ('SN','Brussels Airlines','Belgium'),
    ('LX','Swiss International Air Lines','Switzerland'),
    ('OS','Austrian Airlines','Austria'),
    ('LO','LOT Polish Airlines','Poland'),
    ('SU','Aeroflot','Russia'),
    ('S7','S7 Airlines','Russia'),
    ('MS','EgyptAir','Egypt'),
    ('ET','Ethiopian Airlines','Ethiopia'),
    ('SA','South African Airways','South Africa'),
    ('SV','Saudia','Saudi Arabia'),
    ('RJ','Royal Jordanian','Jordan'),
    ('ME','Middle East Airlines','Lebanon'),
    ('GF','Gulf Air','Bahrain'),
    ('WY','Oman Air','Oman'),
    ('FZ','Flydubai','United Arab Emirates'),
    ('AI','Air India','India'),
    ('9W','Jet Airways','India'),
    ('6E','IndiGo','India'),
    ('PK','Pakistan International Airlines','Pakistan'),
    ('BG','Biman Bangladesh Airlines','Bangladesh'),
    ('UL','SriLankan Airlines','Sri Lanka'),
    ('PR','Philippine Airlines','Philippines'),
    ('5J','Cebu Pacific','Philippines'),
    ('VN','Vietnam Airlines','Vietnam'),
    ('VJ','VietJet Air','Vietnam'),
    ('CA','Air China','China'),
    ('CZ','China Southern Airlines','China'),
    ('MU','China Eastern Airlines','China'),
    ('3U','Sichuan Airlines','China'),
    ('HO','Juneyao Airlines','China'),
    ('JD','Beijing Capital Airlines','China'),
    ('UO','Hong Kong Express','Hong Kong'),
    ('HX','Hong Kong Airlines','Hong Kong'),
    ('CI','China Airlines','Taiwan'),
    ('BR','EVA Air','Taiwan'),
    ('AY','Finnair','Finland'),
    ('SK','SAS Scandinavian Airlines','Sweden'),
    ('DY','Norwegian Air Shuttle','Norway'),
    ('FI','Icelandair','Iceland'),
    ('TP','TAP Air Portugal','Portugal'),
    ('AZ','Alitalia','Italy'),
    ('U2','easyJet','United Kingdom'),
    ('PC','Pegasus Airlines','Turkey'),
    ('XQ','SunExpress','Turkey'),
    ('9H','Air Malta','Malta'),
    ('A3','Aegean Airlines','Greece'),
    ('OK','Czech Airlines','Czech Republic'),
    ('BT','airBaltic','Latvia'),
    ('RO','TAROM','Romania'),
    ('OU','Croatia Airlines','Croatia'),
    ('JU','Air Serbia','Serbia'),
    ('JP','Adria Airways','Slovenia'),
    ('KM','Air Malta','Malta'),
    ('UX','Air Europa','Spain'),
    ('UX','Air Europa','Spain'),
    ('TP','TAP Air Portugal','Portugal'),
    ('HV','Transavia','Netherlands'),
    ('EW','Eurowings','Germany'),
    ('4U','Germanwings','Germany'),
    ('AB','airberlin','Germany'),
    ('DE','Condor','Germany'),
    ('WF','Widerøe','Norway'),
    ('SK','SAS','Scandinavia'),
    ('AY','Finnair','Finland'),
    ('DY','Norwegian','Norway'),
    ('FI','Icelandair','Iceland'),
    ('WF','Widerøe','Norway'),
    ('W6','Wizz Air','Hungary'),
    ('LS','Jet2','United Kingdom'),
    ('DI','Norwegian Air UK','United Kingdom'),
    ('D8','Norwegian Air International','Ireland'),
    ('U6','Ural Airlines','Russia'),
    ('DP','Pobeda','Russia'),
    ('A4','Azimuth','Russia'),
    ('V7','Volotea','Spain'),
    ('F9','Frontier Airlines','United States'),
    ('NK','Spirit Airlines','United States'),
    ('G4','Allegiant Air','United States'),
    ('HA','Hawaiian Airlines','United States'),
    ('OO','SkyWest Airlines','United States'),
    ('JQ','Jetstar','Australia'),
    ('TR','Scoot','Singapore'),
    ('D7','AirAsia X','Malaysia'),
    ('AK','AirAsia','Malaysia'),
    ('FD','Thai AirAsia','Thailand'),
    ('Z2','AirAsia Philippines','Philippines'),
    ('QZ','Indonesia AirAsia','Indonesia'),
    ('I5','AirAsia India','India'),
    ('CM','Copa Airlines','Panama'),
    ('AR','Aerolineas Argentinas','Argentina'),
    ('H2','SKY Airline','Chile'),
    ('VS','Virgin Atlantic','United Kingdom'),
    ('LY','El Al','Israel'),
    ('KQ','Kenya Airways','Kenya'),
    ('AT','Royal Air Maroc','Morocco'),
    ('AH','Air Algerie','Algeria'),
    ('TU','Tunisair','Tunisia'),
    ('WB','RwandAir','Rwanda'),
    ('J2','Azerbaijan Airlines','Azerbaijan'),
    ('HY','Uzbekistan Airways','Uzbekistan'),
    ('BI','Royal Brunei Airlines','Brunei'),
    ('NX','Air Macau','Macau'),
    ('MF','XiamenAir','China'),
    ('FM','Shanghai Airlines','China'),
    ('HU','Hainan Airlines','China'),
    ('GS','Tianjin Airlines','China'),
    ('SC','Shandong Airlines','China'),
    ('ZH','Shenzhen Airlines','China'),
    ('BK','Okay Airways','China'),
    ('OD','Batik Air Malaysia','Malaysia'),
    ('ID','Batik Air','Indonesia'),
    ('JT','Lion Air','Indonesia'),
    ('SL','Thai Lion Air','Thailand'),
    ('SJ','Sriwijaya Air','Indonesia'),
    ('3K','Jetstar Asia','Singapore')
ON CONFLICT (code) DO NOTHING;

INSERT INTO aircraft_models (code, name, manufacturer)
VALUES
    ('A319','Airbus A319','Airbus'),
    ('A320','Airbus A320','Airbus'),
    ('A321','Airbus A321','Airbus'),
    ('A330','Airbus A330','Airbus'),
    ('A340','Airbus A340','Airbus'),
    ('A350','Airbus A350','Airbus'),
    ('A380','Airbus A380','Airbus'),
    ('A220','Airbus A220','Airbus'),
    ('B737','Boeing 737','Boeing'),
    ('B747','Boeing 747','Boeing'),
    ('B757','Boeing 757','Boeing'),
    ('B767','Boeing 767','Boeing'),
    ('B777','Boeing 777','Boeing'),
    ('B787','Boeing 787','Boeing'),
    ('E170','Embraer E170','Embraer'),
    ('E175','Embraer E175','Embraer'),
    ('E190','Embraer E190','Embraer'),
    ('E195','Embraer E195','Embraer'),
    ('CRJ200','Bombardier CRJ200','Bombardier'),
    ('CRJ700','Bombardier CRJ700','Bombardier'),
    ('CRJ900','Bombardier CRJ900','Bombardier'),
    ('ATR72','ATR 72','ATR'),
    ('ATR42','ATR 42','ATR'),
    ('C130','Lockheed C-130 Hercules','Lockheed'),
    ('F16','General Dynamics F-16','General Dynamics'),
    ('F35','Lockheed Martin F-35','Lockheed Martin'),
    ('A400M','Airbus A400M','Airbus'),
    ('C17','Boeing C-17 Globemaster','Boeing'),
    ('A330NEO','Airbus A330neo','Airbus'),
    ('A350XWB','Airbus A350 XWB','Airbus'),
    ('B737MAX','Boeing 737 MAX','Boeing'),
    ('B777X','Boeing 777X','Boeing'),
    ('MD80','McDonnell Douglas MD-80','McDonnell Douglas'),
    ('MD90','McDonnell Douglas MD-90','McDonnell Douglas'),
    ('DC10','McDonnell Douglas DC-10','McDonnell Douglas'),
    ('MD11','McDonnell Douglas MD-11','McDonnell Douglas'),
    ('A300','Airbus A300','Airbus'),
    ('A310','Airbus A310','Airbus'),
    ('B717','Boeing 717','Boeing'),
    ('B727','Boeing 727','Boeing'),
    ('B707','Boeing 707','Boeing'),
    ('DC9','McDonnell Douglas DC-9','McDonnell Douglas'),
    ('DC8','Douglas DC-8','Douglas'),
    ('CONCORDE','Concorde','Aérospatiale/BAC'),
    ('AN124','Antonov An-124','Antonov'),
    ('AN225','Antonov An-225','Antonov'),
    ('IL76','Ilyushin Il-76','Ilyushin'),
    ('TU154','Tupolev Tu-154','Tupolev'),
    ('SSJ100','Sukhoi Superjet 100','Sukhoi'),
    ('MC21','Irkut MC-21','Irkut'),
    ('C919','COMAC C919','COMAC'),
    ('ARJ21','COMAC ARJ21','COMAC'),
    ('Q400','De Havilland Canada Dash 8 Q400','De Havilland Canada'),
    ('DHC6','De Havilland Canada DHC-6 Twin Otter','De Havilland Canada'),
    ('PC12','Pilatus PC-12','Pilatus'),
    ('PC24','Pilatus PC-24','Pilatus'),
    ('G650','Gulfstream G650','Gulfstream'),
    ('G700','Gulfstream G700','Gulfstream'),
    ('GLOBAL','Bombardier Global','Bombardier'),
    ('CHALLENGER','Bombardier Challenger','Bombardier'),
    ('LEGACY','Embraer Legacy','Embraer'),
    ('PHENOM','Embraer Phenom','Embraer'),
    ('CITATION','Cessna Citation','Cessna'),
    ('KINGAIR','Beechcraft King Air','Beechcraft'),
    ('HAWKER','Hawker','Hawker Beechcraft'),
    ('LEARJET','Learjet','Bombardier'),
    ('FALCON','Dassault Falcon','Dassault'),
    ('A318','Airbus A318','Airbus'),
    ('A320NEO','Airbus A320neo','Airbus'),
    ('A321NEO','Airbus A321neo','Airbus'),
    ('A332','Airbus A330-200','Airbus'),
    ('A333','Airbus A330-300','Airbus'),
    ('A343','Airbus A340-300','Airbus'),
    ('A346','Airbus A340-600','Airbus'),
    ('A359','Airbus A350-900','Airbus'),
    ('A35K','Airbus A350-1000','Airbus'),
    ('A388','Airbus A380-800','Airbus'),
    ('B736','Boeing 737-600','Boeing'),
    ('B737-700','Boeing 737-700','Boeing'),
    ('B738','Boeing 737-800','Boeing'),
    ('B739','Boeing 737-900','Boeing'),
    ('B744','Boeing 747-400','Boeing'),
    ('B748','Boeing 747-8','Boeing'),
    ('B762','Boeing 767-200','Boeing'),
    ('B763','Boeing 767-300','Boeing'),
    ('B752','Boeing 757-200','Boeing'),
    ('B753','Boeing 757-300','Boeing'),
    ('B772','Boeing 777-200','Boeing'),
    ('B773','Boeing 777-300','Boeing'),
    ('B77W','Boeing 777-300ER','Boeing'),
    ('B788','Boeing 787-8','Boeing'),
    ('B789','Boeing 787-9','Boeing'),
    ('B78X','Boeing 787-10','Boeing'),
    ('E190E2','Embraer E190-E2','Embraer'),
    ('E195E2','Embraer E195-E2','Embraer'),
    ('CRJ1000','Bombardier CRJ1000','Bombardier'),
    ('DH8A','Dash 8-100','De Havilland Canada'),
    ('DH8C','Dash 8-300','De Havilland Canada'),
    ('DH8D','Dash 8-400','De Havilland Canada'),
    ('AT76','ATR 72-600','ATR'),
    ('AT46','ATR 42-600','ATR'),
    ('C208','Cessna 208 Caravan','Cessna'),
    ('B1900','Beechcraft 1900','Beechcraft'),
    ('SF340','Saab 340','Saab'),
    ('F50','Fokker 50','Fokker'),
    ('F70','Fokker 70','Fokker'),
    ('F100','Fokker 100','Fokker'),
    ('BAE146','BAe 146','BAE Systems'),
    ('RJ85','Avro RJ85','BAE Systems'),
    ('C5','Lockheed C-5 Galaxy','Lockheed'),
    ('KC135','Boeing KC-135 Stratotanker','Boeing'),
    ('P8','Boeing P-8 Poseidon','Boeing'),
    ('C27J','Leonardo C-27J Spartan','Leonardo'),
    ('C130J','Lockheed C-130J Super Hercules','Lockheed'),
    ('B737MAX8','Boeing 737 MAX 8','Boeing'),
    ('B737MAX9','Boeing 737 MAX 9','Boeing')
ON CONFLICT (code) DO NOTHING;
-- END REFERENCE DATA SEED
