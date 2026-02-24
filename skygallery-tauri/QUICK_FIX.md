# 🔧 Config Düzeltmesi

## Sorun
Tauri 2.0'da `devPath`, `distDir`, `withGlobalTauri` artık `build` objesi içinde değil.

## Çözüm
✅ Config dosyası güncellendi:
- `devPath` ve `distDir` kaldırıldı (Tauri otomatik buluyor)
- `withGlobalTauri` `app` objesine taşındı

## Test
```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## Not
Tauri 2.0 frontend path'ini otomatik olarak şu sırayla arar:
1. `vite.config.js`'deki `build.outDir`
2. Varsayılan: `dist/` klasörü
3. Development: Vite dev server (port 1420)
