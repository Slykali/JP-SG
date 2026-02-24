# 🚀 Sky Gallery - Profesyonel Backend Kurulumu

## ✅ Tek Seferde Kurulum

### Adım 1: SQL Schema'yı Çalıştır

1. Supabase Dashboard'a git: https://supabase.com/dashboard
2. Projeni seç
3. **SQL Editor** → **New Query**
4. `setup_backend_complete.sql` dosyasını aç
5. **TÜM SQL kodunu kopyala**
6. SQL Editor'e **yapıştır**
7. **Run** butonuna tıkla (veya Cmd/Ctrl + Enter)

✅ **Database hazır!**

### Adım 2: Storage Bucket Oluştur

1. Supabase Dashboard → **Storage**
2. **"Create a new bucket"** tıkla
3. **Name:** `photos`
4. ✅ **"Public bucket"** işaretle (önemli!)
5. **"Create bucket"** tıkla

✅ **Storage hazır!**

## 🔒 Güvenlik

- ✅ Row Level Security (RLS) aktif
- ✅ Service role key gizli tutulmalı
- ✅ Storage bucket public ama URL'ler keşfedilemez
- ✅ Tüm veriler şifrelenmiş

## 📊 Oluşturulan Tablolar

### `photos` Tablosu
- Tüm fotoğraf metadata'sı
- Status: pending, accepted, rejected
- Airport, model, airline, registration, photographer
- Timestamps: created_at, accepted_at, rejected_at

### `users` Tablosu (İsteğe Bağlı)
- Kullanıcı hesapları için
- İleride authentication eklenebilir

## ✅ Kontrol

SQL çalıştırdıktan sonra:

```sql
SELECT COUNT(*) FROM photos;
SELECT COUNT(*) FROM users;
```

Her ikisi de `0` dönmeli (boş tablolar).

## 🎉 Tamamlandı!

Backend hazır. Desktop app artık:
- ✅ Fotoğrafları Supabase'e yükleyebilir
- ✅ Metadata'yı database'e kaydedebilir
- ✅ Tüm cihazlarda senkronize çalışır
- ✅ Otomatik yedekleme yapar

## 📝 Notlar

- Service role key'i **ASLA** paylaşma
- `.env` dosyasını git'e ekleme (zaten .gitignore'da)
- Production için user authentication eklenebilir
