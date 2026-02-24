-- ============================================
-- Sky Gallery – Supabase (PostgreSQL) şeması
-- ============================================
-- Prisma schema ile tam uyumlu. Supabase Dashboard → SQL Editor'da çalıştırın.
-- ============================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- User: role = 'admin' | 'mod' (screener) | 'user'
CREATE TABLE IF NOT EXISTS "User" (
  id                 TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  username           TEXT UNIQUE NOT NULL,
  email              TEXT UNIQUE,
  "passwordHash"      TEXT,
  "displayName"       TEXT,
  role                TEXT NOT NULL DEFAULT 'user' CHECK (role IN ('admin', 'mod', 'user')),
  banned              BOOLEAN NOT NULL DEFAULT false,
  "cameraModel"       TEXT,
  bio                 TEXT,
  "instagramUsername" TEXT,
  "twitterUsername"   TEXT,
  "createdAt"         TIMESTAMPTZ NOT NULL DEFAULT now(),
  "updatedAt"         TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Aircraft
CREATE TABLE IF NOT EXISTS "Aircraft" (
  id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  registration TEXT UNIQUE NOT NULL,
  type         TEXT,
  airline      TEXT,
  "createdAt"  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Car
CREATE TABLE IF NOT EXISTS "Car" (
  id        TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  make      TEXT,
  model     TEXT,
  year      INTEGER,
  "createdAt" TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Tag
CREATE TABLE IF NOT EXISTS "Tag" (
  id   TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  name TEXT UNIQUE NOT NULL
);

-- Photo: status = 'PENDING' | 'APPROVED' | 'REJECTED'
CREATE TABLE IF NOT EXISTS "Photo" (
  id             TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  filename       TEXT NOT NULL,
  "originalPath" TEXT NOT NULL,
  "thumbnailPath" TEXT,
  status         TEXT NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
  "cameraMake"   TEXT,
  "cameraModel"  TEXT,
  "lensModel"    TEXT,
  "focalLength"  DOUBLE PRECISION,
  "shutterSpeed" TEXT,
  iso            INTEGER,
  "dateTaken"    TIMESTAMPTZ,
  "aircraftId"   TEXT REFERENCES "Aircraft"(id),
  "carId"        TEXT REFERENCES "Car"(id),
  airport        TEXT,
  "userId"       TEXT REFERENCES "User"(id),
  "createdAt"    TIMESTAMPTZ NOT NULL DEFAULT now(),
  "updatedAt"    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- PhotoTag (many-to-many)
CREATE TABLE IF NOT EXISTS "PhotoTag" (
  "photoId" TEXT NOT NULL REFERENCES "Photo"(id) ON DELETE CASCADE,
  "tagId"   TEXT NOT NULL REFERENCES "Tag"(id) ON DELETE CASCADE,
  PRIMARY KEY ("photoId", "tagId")
);

-- Comment
CREATE TABLE IF NOT EXISTS "Comment" (
  id        TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  content   TEXT NOT NULL,
  "photoId" TEXT NOT NULL REFERENCES "Photo"(id) ON DELETE CASCADE,
  "userId"  TEXT NOT NULL REFERENCES "User"(id),
  "createdAt" TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Like
CREATE TABLE IF NOT EXISTS "Like" (
  id        TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  "photoId" TEXT NOT NULL REFERENCES "Photo"(id) ON DELETE CASCADE,
  "userId"  TEXT NOT NULL REFERENCES "User"(id),
  "createdAt" TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE ("photoId", "userId")
);

-- ModerationDecision
CREATE TABLE IF NOT EXISTS "ModerationDecision" (
  id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  "photoId"    TEXT NOT NULL REFERENCES "Photo"(id) ON DELETE CASCADE,
  decision     TEXT NOT NULL,
  reason       TEXT,
  "moderatorId" TEXT,
  "createdAt"  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Report: status = 'OPEN' | 'RESOLVED'
CREATE TABLE IF NOT EXISTS "Report" (
  id          TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  "photoId"   TEXT NOT NULL REFERENCES "Photo"(id) ON DELETE CASCADE,
  reason      TEXT NOT NULL,
  "reporterId" TEXT NOT NULL REFERENCES "User"(id),
  status      TEXT NOT NULL DEFAULT 'OPEN' CHECK (status IN ('OPEN', 'RESOLVED')),
  "createdAt" TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ScreenerPassword: admin-created passes for screener login (one_time | 7_day | unlimited)
CREATE TABLE IF NOT EXISTS "ScreenerPassword" (
  id           TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  "passwordHash" TEXT NOT NULL,
  type         TEXT NOT NULL CHECK (type IN ('one_time', '7_day', 'unlimited')),
  "expiresAt"  TIMESTAMPTZ,
  "usedAt"     TIMESTAMPTZ,
  "createdById" TEXT,
  "createdAt"  TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- PasswordResetToken: şifremi unuttum tek kullanımlık token
CREATE TABLE IF NOT EXISTS "PasswordResetToken" (
  id         TEXT PRIMARY KEY DEFAULT gen_random_uuid()::text,
  "userId"   TEXT NOT NULL REFERENCES "User"(id) ON DELETE CASCADE,
  token      TEXT UNIQUE NOT NULL,
  "expiresAt" TIMESTAMPTZ NOT NULL,
  "createdAt" TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- Indexes (Prisma / backend sorguları ile uyumlu)
CREATE INDEX IF NOT EXISTS "Photo_userId_idx" ON "Photo"("userId");
CREATE INDEX IF NOT EXISTS "Photo_status_idx" ON "Photo"(status);
CREATE INDEX IF NOT EXISTS "Photo_aircraftId_idx" ON "Photo"("aircraftId");
CREATE INDEX IF NOT EXISTS "Comment_photoId_idx" ON "Comment"("photoId");
CREATE INDEX IF NOT EXISTS "Comment_userId_idx" ON "Comment"("userId");
CREATE INDEX IF NOT EXISTS "Like_photoId_idx" ON "Like"("photoId");
CREATE INDEX IF NOT EXISTS "Like_userId_idx" ON "Like"("userId");
CREATE INDEX IF NOT EXISTS "ModerationDecision_photoId_idx" ON "ModerationDecision"("photoId");
CREATE INDEX IF NOT EXISTS "Report_photoId_idx" ON "Report"("photoId");
CREATE INDEX IF NOT EXISTS "Report_reporterId_idx" ON "Report"("reporterId");
CREATE INDEX IF NOT EXISTS "ScreenerPassword_type_idx" ON "ScreenerPassword"(type);
CREATE INDEX IF NOT EXISTS "ScreenerPassword_expiresAt_idx" ON "ScreenerPassword"("expiresAt");
CREATE INDEX IF NOT EXISTS "PasswordResetToken_token_idx" ON "PasswordResetToken"(token);
CREATE INDEX IF NOT EXISTS "PasswordResetToken_expiresAt_idx" ON "PasswordResetToken"("expiresAt");

-- updatedAt trigger
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW."updatedAt" = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS "User_updated_at" ON "User";
CREATE TRIGGER "User_updated_at"
  BEFORE UPDATE ON "User"
  FOR EACH ROW EXECUTE PROCEDURE update_updated_at();

DROP TRIGGER IF EXISTS "Photo_updated_at" ON "Photo";
CREATE TRIGGER "Photo_updated_at"
  BEFORE UPDATE ON "Photo"
  FOR EACH ROW EXECUTE PROCEDURE update_updated_at();

-- RLS (Row Level Security)
ALTER TABLE "User" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Aircraft" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Car" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Tag" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Photo" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "PhotoTag" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Comment" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Like" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "ModerationDecision" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "Report" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "ScreenerPassword" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "PasswordResetToken" ENABLE ROW LEVEL SECURITY;

-- Policy: backend service role tüm tablolara erişir
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'User' AND policyname = 'allow_all_user') THEN
    CREATE POLICY "allow_all_user" ON "User" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Photo' AND policyname = 'allow_all_photo') THEN
    CREATE POLICY "allow_all_photo" ON "Photo" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Aircraft' AND policyname = 'allow_all_aircraft') THEN
    CREATE POLICY "allow_all_aircraft" ON "Aircraft" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Tag' AND policyname = 'allow_all_tag') THEN
    CREATE POLICY "allow_all_tag" ON "Tag" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'PhotoTag' AND policyname = 'allow_all_phototag') THEN
    CREATE POLICY "allow_all_phototag" ON "PhotoTag" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Comment' AND policyname = 'allow_all_comment') THEN
    CREATE POLICY "allow_all_comment" ON "Comment" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Like' AND policyname = 'allow_all_like') THEN
    CREATE POLICY "allow_all_like" ON "Like" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'ModerationDecision' AND policyname = 'allow_all_moderation') THEN
    CREATE POLICY "allow_all_moderation" ON "ModerationDecision" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Report' AND policyname = 'allow_all_report') THEN
    CREATE POLICY "allow_all_report" ON "Report" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'Car' AND policyname = 'allow_all_car') THEN
    CREATE POLICY "allow_all_car" ON "Car" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'ScreenerPassword' AND policyname = 'allow_all_screenerpassword') THEN
    CREATE POLICY "allow_all_screenerpassword" ON "ScreenerPassword" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;
DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'PasswordResetToken' AND policyname = 'allow_all_passwordresettoken') THEN
    CREATE POLICY "allow_all_passwordresettoken" ON "PasswordResetToken" FOR ALL USING (true) WITH CHECK (true);
  END IF;
END $$;

-- Mevcut veritabanında eksik kolon varsa ekle (güncelleme senaryosu)
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS email TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "passwordHash" TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "displayName" TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS role TEXT DEFAULT 'user';
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS banned BOOLEAN DEFAULT false;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "cameraModel" TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS bio TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "instagramUsername" TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "twitterUsername" TEXT;
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "createdAt" TIMESTAMPTZ DEFAULT now();
ALTER TABLE "User" ADD COLUMN IF NOT EXISTS "updatedAt" TIMESTAMPTZ DEFAULT now();

-- Report için FK (eski şemada yoksa eklenemez; yeni kurulumda zaten var)
-- Not: Report zaten CREATE TABLE içinde FK ile tanımlı. Eski DB'de Report varsa ALTER gerekebilir:
-- ALTER TABLE "Report" ADD CONSTRAINT "Report_photoId_fkey" FOREIGN KEY ("photoId") REFERENCES "Photo"(id) ON DELETE CASCADE;
-- ALTER TABLE "Report" ADD CONSTRAINT "Report_reporterId_fkey" FOREIGN KEY ("reporterId") REFERENCES "User"(id);

-- Seed: Hiç kullanıcı eklenmiyor. İlk kullanıcı uygulama üzerinden kayıt ile oluşturulur.

-- ============================================
-- Bitti. Prisma + Sky Gallery backend ile senkron.
-- Şifre değiştir: Ayarlar > Şifre değiştir | Şifremi unuttum: Giriş > Şifremi unuttum
-- ============================================
