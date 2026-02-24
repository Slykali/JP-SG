# 🧪 Tauri Test Talimatları

## Hızlı Test

Terminal'de şu komutu çalıştır:

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## Ne Olacak?

1. **İlk çalıştırmada**: Rust dependencies indirilecek (5-10 dakika)
2. **Sonraki çalıştırmalarda**: Hızlı başlayacak
3. **Uygulama açılacak**: Native window açılacak, login ekranı göreceksin

## Beklenen Çıktı

```
> skygallery@1.0.0 tauri:dev
> tauri dev

  Compiling skygallery v1.0.0
  ...
  Finished dev [unoptimized + debuginfo] target(s) in XX.XXs
  Running `cargo tauri dev`
  App:dev (v2.x.x) ready in XXXms
```

## Sorun Giderme

### "command not found: tauri"
```bash
npm install
```

### "Rust not found"
```bash
source "$HOME/.cargo/env"
```

### "Permission denied"
```bash
chmod +x node_modules/.bin/tauri
```

## Başarılı Olursa

✅ Native window açılacak
✅ Login ekranı görünecek
✅ Modern dark theme UI çalışacak

## Sonraki Adımlar

1. Supabase entegrasyonu ekle
2. Fotoğraf yükleme implement et
3. Screener panel ekle
4. Production build yap
