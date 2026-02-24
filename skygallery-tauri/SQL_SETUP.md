# 📋 SQL Setup - Sky Gallery Tauri

## ✅ SQL Dosyası Hazır

`supabase_complete_setup.sql` dosyası Tauri projesine kopyalandı.

## 🚀 Kurulum Adımları

### 1. Supabase Dashboard'a Git

https://zwmufkoxaraqbmhblair.supabase.co

### 2. SQL Editor'ü Aç

1. Sol menüden **SQL Editor**
2. **New query** butonuna tıkla

### 3. SQL Dosyasını Çalıştır

1. `supabase_complete_setup.sql` dosyasını aç
2. **TÜM SQL'i kopyala** (Ctrl+A, Ctrl+C)
3. SQL Editor'e yapıştır (Ctrl+V)
4. **Run** butonuna tıkla
5. 2-3 dakika bekle (tüm tablolar oluşturulacak)

### 4. Storage Bucket Oluştur

1. Sol menüden **Storage**
2. **New bucket** butonuna tıkla
3. **Bucket name**: `photos`
4. **Public bucket**: ✅ İşaretle (önemli!)
5. **Create bucket**

## 📊 SQL Dosyası İçeriği

- ✅ Tüm tablolar (users, photos, notifications, vb.)
- ✅ RLS (Row Level Security) policies
- ✅ Triggers ve functions
- ✅ Views (statistics, vb.)
- ✅ Indexes (performance için)
- ✅ Reference data (airports, airlines, aircraft_models)

## ✅ Kontrol Listesi

- [ ] SQL schema çalıştırıldı
- [ ] Storage bucket `photos` oluşturuldu
- [ ] Bucket public olarak ayarlandı
- [ ] Test edildi

## 🧪 Test

SQL çalıştırdıktan sonra:

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## 📝 Notlar

- SQL dosyası **idempotent** (birden fazla kez çalıştırılabilir)
- Tüm tablolar ve policies güvenli şekilde oluşturulur
- Mevcut veriler korunur (IF NOT EXISTS kullanılır)

## 🐛 Sorun Giderme

### "relation already exists"
- Normal, SQL idempotent (güvenli)

### "permission denied"
- Service role key kullanıldığından emin ol

### "bucket not found"
- Storage bucket `photos` oluşturuldu mu?
- Bucket public mi?
