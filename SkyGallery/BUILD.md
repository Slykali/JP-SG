# Sky Gallery – Build (DMG + EXE)

Bu dosya **macOS (.dmg)** ve **Windows (.exe)** kurulum paketlerini nasıl üreteceğini açıklar.

---

## Gereksinimler

- **Node.js** (v18+)
- **Rust** (rustup)
- **macOS:** Xcode Command Line Tools (`xcode-select --install`)
- **Windows:** Visual Studio Build Tools (C++ workload) veya Visual Studio

---

## 1. Bağımlılıklar

```bash
cd SkyGallery
npm install
cd server && npm install && cd ..
```

---

## 2. macOS – DMG paketi

**macOS üzerinde** çalıştır:

```bash
cd SkyGallery
npm run build
npm run tauri build
```

**Çıktılar:**

- **DMG (kurulum diski):**  
  `src-tauri/target/release/bundle/dmg/Sky Gallery_1.0.0_aarch64.dmg` (Apple Silicon)  
  veya  
  `src-tauri/target/release/bundle/dmg/Sky Gallery_1.0.0_x64.dmg` (Intel)

- **.app:**  
  `src-tauri/target/release/bundle/macos/Sky Gallery.app`

Kullanıcıya dağıtmak için **.dmg** dosyasını paylaş.

---

## 3. Windows – EXE paketi

**Windows üzerinde** çalıştır:

```bash
cd SkyGallery
npm run build
npm run tauri build
```

**Çıktılar:**

- **EXE (kurulumsuz):**  
  `src-tauri\target\release\Sky Gallery.exe`

- **Kurulumcu (MSI/NSIS):**  
  `src-tauri\target\release\bundle\msi\Sky Gallery_1.0.0_x64_en-US.msi`  
  veya  
  `src-tauri\target\release\bundle\nsis\Sky Gallery_1.0.0_x64-setup.nsis.exe`

Kullanıcıya dağıtmak için **.msi** veya **.nsis.exe** kurulum dosyasını veya doğrudan **.exe** dosyasını paylaş.

---

## 4. Tek komut (frontend + Tauri)

Hem frontend hem Tauri paketini tek seferde üretmek için:

```bash
cd SkyGallery
npm run build:full
```

Bu komut sırayla:

1. `npm run server:build` (backend build)
2. `npm run build` (Vite/frontend)
3. `npm run tauri:build` (DMG/EXE)

---

## 5. Özet tablo

| Platform  | Komut              | Çıktı (özet)                          |
|----------|---------------------|----------------------------------------|
| **macOS**  | `npm run tauri build` | `.dmg` + `.app` (bundle klasöründe)   |
| **Windows** | `npm run tauri build` | `.exe` + `.msi` / `.nsis.exe` (bundle) |

**Not:** Windows .exe/.msi üretmek için build’i **Windows** makinede yapman gerekir. Mac’te Windows için cross-build mümkün değildir; Windows’ta CI (GitHub Actions vb.) veya bir Windows PC/VM kullan.

---

## 6. Kısayol tuşları (build içinde)

**build/KISAYOLLAR.txt** — Klavye kısayollarının listesi (TR/EN). Bu dosya Tauri build ile pakete eklenir; kurulum sonrası uygulama klasöründe veya bundle içinde bulunur.

---

## 8. Veritabanı (Supabase SQL)

Tam şema: proje kökündeki **skygallery_supabase_release.sql** (JP klasöründe). Supabase Dashboard → SQL Editor'da çalıştır. Tablolar: User, Aircraft, Car, Tag, Photo, PhotoTag, Comment, Like, ModerationDecision, Report, ScreenerPassword, PasswordResetToken + indeksler, RLS, trigger'lar.

---

## 9. Geliştirme (paket üretmeden çalıştırma)

```bash
cd SkyGallery
npm run dev
```

Backend + Tauri penceresi birlikte açılır.
