# 🚀 Supabase Setup - Adım Adım

## ✅ 1. .env Dosyası Oluşturuldu

`.env` dosyası oluşturuldu ve yeni Supabase bilgileri eklendi:
- URL: `https://zwmufkoxaraqbmhblair.supabase.co`
- Service Role Key: Eklendi ✅

## 📋 2. SQL Schema'yı Çalıştır

### Adımlar:

1. **Supabase Dashboard'a git**: https://zwmufkoxaraqbmhblair.supabase.co
2. **SQL Editor'ü aç**: Sol menüden **SQL Editor**
3. **Yeni query oluştur**: **New query**
4. **SQL dosyasını aç**: Ana klasördeki `supabase_complete_setup.sql`
5. **Tüm SQL'i kopyala** ve SQL Editor'e yapıştır
6. **Run** butonuna tıkla

### SQL Dosyası Konumu:
```
/Users/suloymans2suloymans2/Downloads/JP/supabase_complete_setup.sql
```

## 📦 3. Storage Bucket Oluştur

1. **Supabase Dashboard** → **Storage** (sol menü)
2. **New bucket** butonuna tıkla
3. **Bucket name**: `photos`
4. **Public bucket**: ✅ İşaretle (önemli!)
5. **Create bucket**

## 🧪 4. Test Et

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## ✅ Kontrol Listesi

- [x] .env dosyası oluşturuldu
- [ ] SQL schema çalıştırıldı
- [ ] Storage bucket `photos` oluşturuldu
- [ ] Uygulama test edildi

## 🔍 Sorun Giderme

### "Login failed"
- SQL schema çalıştırıldı mı?
- `users` tablosu var mı? (SQL Editor → Table Editor → users)

### "Upload failed"
- Storage bucket `photos` oluşturuldu mu?
- Bucket public mi? (Storage → photos → Settings → Public)

### "User not found"
- Signup sonrası user profile oluşturuldu mu?
- SQL schema'da `users` tablosu var mı?

## 📝 Notlar

- **Service Role Key kullanılıyor** ✅ (anon key değil)
- **Storage bucket public olmalı** ✅
- **SQL schema tüm tabloları oluşturur** ✅
