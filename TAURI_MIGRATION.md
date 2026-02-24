# 🚀 Tauri Migration Plan - Sky Gallery

## Neden Tauri?

✅ **Native Binary** - Herkesin bilgisayarına kurabilir, Python runtime gerekmez
✅ **Küçük Boyut** - ~5-10 MB (Python + PyInstaller = 100+ MB)
✅ **Hızlı Başlangıç** - Native kod, Python'dan çok daha hızlı
✅ **Modern Teknoloji** - Rust backend + Web frontend
✅ **Cross-Platform** - macOS, Windows, Linux tek kod tabanı

## Teknoloji Stack

- **Backend**: Rust (native, hızlı, güvenli)
- **Frontend**: HTML/CSS/JavaScript (mevcut UI'ı kolayca taşıyabiliriz)
- **Framework**: Tauri 2.0
- **Database**: Supabase (Rust client)

## Proje Yapısı

```
skygallery-tauri/
├── src-tauri/          # Rust backend
│   ├── src/
│   │   ├── main.rs     # Tauri app entry
│   │   ├── commands.rs # Backend commands (Supabase, file ops)
│   │   └── lib.rs      # Core logic
│   ├── Cargo.toml      # Rust dependencies
│   └── tauri.conf.json # Tauri config
├── src/                # Web frontend
│   ├── index.html      # Main HTML
│   ├── styles.css      # Styles (mevcut UI'dan)
│   └── main.js         # Frontend logic
└── package.json        # Frontend dependencies
```

## Migration Adımları

### 1. Tauri Projesi Oluştur ✅
```bash
npm create tauri-app@latest skygallery-tauri
cd skygallery-tauri
```

### 2. Frontend (HTML/CSS/JS)
- Mevcut PyQt6 UI'ı HTML/CSS'e çevir
- Sidebar, gallery preview, login dialog
- Modern dark theme (mevcut stilleri kullan)

### 3. Rust Backend
- Supabase client (supabase-rs)
- File operations (photo upload/download)
- Authentication
- Screener logic

### 4. Tauri Commands
- `upload_photo` - Fotoğraf yükleme
- `get_gallery` - Gallery verilerini getir
- `screener_accept/reject` - Screener işlemleri
- `login/logout` - Authentication

### 5. Build & Distribute
- `npm run tauri build` - Native binary oluştur
- macOS: `.app` bundle
- Windows: `.exe`
- Linux: `.AppImage` veya `.deb`

## Avantajlar

1. **Kurulum Kolaylığı**: Kullanıcı sadece `.app` veya `.exe` çalıştırır
2. **Hızlı**: Native Rust kodu, Python'dan 10-100x daha hızlı
3. **Küçük**: Binary boyutu çok küçük
4. **Güvenli**: Rust'ın memory safety özellikleri
5. **Modern**: Web teknolojileri ile modern UI

## Tahmini Süre

- **Setup**: 1 saat
- **Frontend Migration**: 2-3 saat
- **Backend Migration**: 3-4 saat
- **Testing & Polish**: 2 saat
- **Toplam**: ~8-10 saat

## Başlayalım mı?

Tauri projesini oluşturup başlayalım! 🚀
