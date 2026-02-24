# 🧪 Test Checklist - Sky Gallery Tauri

## ✅ Pre-Test Kontrolleri

- [x] Rust kurulu (`rustc --version`)
- [x] Node.js kurulu (`node --version`)
- [x] `.env` dosyası var (Supabase credentials)
- [x] SQL schema çalıştırıldı
- [x] Storage bucket `photos` oluşturuldu
- [x] Backend kodları hazır

## 🚀 Test Komutu

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## 📋 Test Senaryoları

### 1. Uygulama Başlatma
- [ ] Uygulama açılıyor mu?
- [ ] Login ekranı görünüyor mu?
- [ ] Hata mesajı yok mu?

### 2. Login/Signup
- [ ] Yeni kullanıcı kaydı yapılabiliyor mu?
- [ ] Login çalışıyor mu?
- [ ] Hata mesajları doğru mu?

### 3. Gallery
- [ ] Gallery yükleniyor mu?
- [ ] Fotoğraflar görünüyor mu?
- [ ] Fotoğraf tıklanınca açılıyor mu?

### 4. Upload
- [ ] Fotoğraf seçilebiliyor mu?
- [ ] Upload çalışıyor mu?
- [ ] Metadata kaydediliyor mu?

### 5. Screener Panel (Eğer screener isen)
- [ ] Pending fotoğraflar görünüyor mu?
- [ ] Accept çalışıyor mu?
- [ ] Reject çalışıyor mu?

## 🐛 Beklenen Hatalar

### "Connection failed"
- SQL schema çalıştırıldı mı?
- `.env` dosyası doğru mu?

### "Upload failed"
- Storage bucket `photos` var mı?
- Bucket public mi?

### "User not found"
- Signup çalıştı mı?
- SQL schema'da `users` tablosu var mı?

## ✅ Başarı Kriterleri

1. ✅ Uygulama açılıyor
2. ✅ Login/Signup çalışıyor
3. ✅ Gallery yükleniyor
4. ✅ Upload çalışıyor
5. ✅ Backend commands çalışıyor

## 📝 Test Sonuçları

Test tarihi: _______________
Test eden: _______________

Sonuçlar:
- [ ] Başarılı
- [ ] Hatalar var (detaylar: _______________)
