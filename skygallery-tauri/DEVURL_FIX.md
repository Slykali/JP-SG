# ✅ DevUrl Sorunu Çözüldü

## Sorun
Tauri `index.html` dosyasını bulamıyordu:
```
asset not found: index.html
```

## Çözüm
✅ `devUrl` eklendi: `http://localhost:1420` (Vite dev server portu)
✅ `distDir` eklendi: `../dist` (Production build için)

## Tauri 2.0 Development Mode

Tauri 2.0 development modda şu şekilde çalışır:

1. **`beforeDevCommand`** çalışır: `npm run dev` → Vite dev server başlar
2. **`devUrl`** ile Tauri hangi URL'den yükleneceğini bilir: `http://localhost:1420`
3. Tauri Vite dev server'a bağlanır ve frontend'i yükler

## Config Yapısı

```json
{
  "build": {
    "beforeDevCommand": "npm run dev",      // Dev server başlat
    "devUrl": "http://localhost:1420",      // Dev server URL'i
    "beforeBuildCommand": "npm run build",  // Production build
    "distDir": "../dist"                    // Build çıktısı
  }
}
```

## Test
```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-tauri
source "$HOME/.cargo/env"
npm run tauri:dev
```

## Beklenen Sonuç
✅ Vite dev server başlayacak (port 1420)
✅ Tauri devUrl'e bağlanacak
✅ Native window açılacak
✅ Login ekranı görünecek
