# 🚀 Sky Gallery - HAZIR BUILD REHBERİ

## ✅ HERŞEY HAZIR!

### 1. .env Dosyasını Oluştur

**macOS/Linux:**
```bash
chmod +x create_env.sh
./create_env.sh
```

**Windows:**
```cmd
create_env.bat
```

**VEYA manuel:**
`.env` dosyası oluştur ve içine şunu yaz:
```
USE_SUPABASE=true
SUPABASE_URL=https://puaoqerutmhupcnqmqzq.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ
```

### 2. Backend Setup (İlk Kez)

**Supabase'de:**
1. SQL Editor → `skygallery_schema.sql` dosyasını çalıştır
2. Storage → `photos` bucket oluştur (Public olmalı)

### 3. BUILD YAP

#### macOS (DMG)
```bash
./build_dmg.sh
```
**Çıktı:** `dist/SkyGallery.dmg`

#### Linux (DEB)
```bash
./build_deb.sh
```
**Çıktı:** `dist/skygallery_1.0.0_amd64.deb`

#### Windows (EXE)
```cmd
build_exe.bat
```
**Çıktı:** `dist/SkyGallery.exe`

## 📦 SİTEYE EKLENECEK DOSYALAR

Build yaptıktan sonra `dist/` klasöründe:

- **macOS:** `SkyGallery.dmg`
- **Linux:** `skygallery_1.0.0_amd64.deb`
- **Windows:** `SkyGallery.exe`

Bu dosyaları sitene yükle!

## ⚡ HIZLI BAŞLANGIÇ

```bash
# 1. .env oluştur
./create_env.sh

# 2. Dependencies yükle
pip install -r requirements.txt

# 3. Build yap (platformuna göre)
./build_dmg.sh    # macOS
./build_deb.sh    # Linux
build_exe.bat     # Windows
```

## ✅ KONTROL LİSTESİ

- [ ] `.env` dosyası var
- [ ] `pip install -r requirements.txt` yapıldı
- [ ] Supabase backend hazır (SQL + Storage)
- [ ] Build script çalıştırıldı
- [ ] `dist/` klasöründe dosya var
- [ ] Dosyalar siteye yüklendi

## 🎉 TAMAM!

Build yaptıktan sonra `dist/` klasöründeki dosyaları sitene yükle. Kullanıcılar indirip kurabilir!
