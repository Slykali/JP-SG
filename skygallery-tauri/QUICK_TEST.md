# ⚡ Hızlı Test - Sky Gallery Tauri

## 🚀 Test Komutu

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## ⏱️ İlk Çalıştırma

- **Rust derlemesi**: 5-10 dakika (ilk seferde)
- **Sonraki çalıştırmalar**: 30-60 saniye
- **Vite dev server**: 2-3 saniye

## ✅ Beklenen Sonuç

1. Vite dev server başlar (http://localhost:1420)
2. Rust derlemesi tamamlanır
3. Native window açılır
4. Login ekranı görünür

## 🎯 Test Adımları

1. **Uygulama açıldı mı?** → Login ekranı görünmeli
2. **Signup dene** → Yeni hesap oluştur
3. **Login dene** → Giriş yap
4. **Gallery görünüyor mu?** → Ana ekranda fotoğraflar
5. **Upload dene** → Fotoğraf yükle

## 🐛 Hata Olursa

### "Connection failed"
- SQL schema çalıştırıldı mı?
- `.env` dosyası doğru mu?

### "Upload failed"
- Storage bucket `photos` var mı?
- Bucket public mi?

### "Compilation error"
- Rust kurulu mu? (`rustc --version`)
- Dependencies yüklendi mi? (`cargo check`)

## 📊 Test Sonuçları

Test edip sonucu paylaş:
- ✅ Başarılı
- ❌ Hata var (hata mesajı: _______________)
