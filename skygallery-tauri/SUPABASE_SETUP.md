# 🔗 Supabase Backend Entegrasyonu

## ✅ Yapılanlar

1. **Rust Supabase Service** eklendi (`src-tauri/src/supabase.rs`)
2. **Tauri Commands** oluşturuldu:
   - `login` - Kullanıcı girişi
   - `signup` - Yeni kullanıcı kaydı
   - `get_gallery` - Galeri fotoğraflarını getir
   - `upload_photo` - Fotoğraf yükle

## 🚀 Yeni Supabase Projesi Oluştur

### 1. Supabase'de Yeni Proje

1. [supabase.com](https://supabase.com) → Sign in
2. **New Project** → Yeni proje oluştur
3. Proje adı: `skygallery` (veya istediğin isim)
4. Database password belirle (kaydet!)
5. Region seç (en yakın)
6. **Create new project** → 2-3 dakika bekle

### 2. SQL Schema'yı Çalıştır

1. Supabase Dashboard → **SQL Editor**
2. `supabase_complete_setup.sql` dosyasını aç
3. Tüm SQL'i kopyala ve SQL Editor'e yapıştır
4. **Run** → Tüm tablolar ve policies oluşturulacak

### 3. Storage Bucket Oluştur

1. Supabase Dashboard → **Storage**
2. **New bucket** → İsim: `photos`
3. **Public bucket** → ✅ (işaretle)
4. **Create bucket**

### 4. API Keys'i Al

1. Supabase Dashboard → **Settings** → **API**
2. **Project URL** → Kopyala (örn: `https://xxxxx.supabase.co`)
3. **service_role** key → Kopyala (⚠️ **anon key değil, service_role!**)

### 5. .env Dosyası Oluştur

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
cp .env.example .env
```

`.env` dosyasını düzenle:
```env
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## 📝 Frontend'den Kullanım

```javascript
import { invoke } from '@tauri-apps/api/core';

// Login
const user = await invoke('login', {
  email: 'user@example.com',
  password: 'password123'
});

// Signup
const newUser = await invoke('signup', {
  email: 'user@example.com',
  password: 'password123',
  photographerName: 'John Doe',
  fullName: 'John Doe'
});

// Get Gallery
const photos = await invoke('get_gallery', { limit: 6 });

// Upload Photo
const photoId = await invoke('upload_photo', {
  fileData: Array.from(new Uint8Array(fileBuffer)),
  filename: 'photo.jpg',
  metadata: {
    airport: 'LTFM',
    aircraft_model: 'A320',
    airline: 'Turkish Airlines',
    registration: 'TC-ABC'
  }
});
```

## 🔧 Test

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## ⚠️ Önemli Notlar

1. **Service Role Key kullan** - Anon key değil!
2. **Storage bucket public olmalı** - Fotoğraflar için
3. **SQL schema'yı çalıştır** - Tüm tablolar gerekli
4. **RLS policies aktif** - Güvenlik için

## 🐛 Sorun Giderme

### "Login failed"
- Supabase URL ve KEY doğru mu?
- `.env` dosyası var mı?
- SQL schema çalıştırıldı mı?

### "Upload failed"
- Storage bucket `photos` oluşturuldu mu?
- Bucket public mi?
- Service role key kullanılıyor mu?

### "User not found"
- SQL schema'da `users` tablosu var mı?
- Signup sonrası user profile oluşturuldu mu?
