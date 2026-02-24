# 🚀 Sky Gallery - Electron Edition

**Cursor gibi profesyonel uygulama!** Electron ile yazıldı.

## 🎯 Neden Electron?

✅ **Cursor, VS Code, Discord gibi** - Aynı teknoloji  
✅ **TypeScript/JavaScript** - Modern, kolay  
✅ **Cross-platform** - macOS, Windows, Linux  
✅ **Web teknolojileri** - HTML/CSS/JS (zaten biliyoruz)  
✅ **Profesyonel görünüm** - Native app gibi  

## 🚀 Hızlı Başlangıç

### 1. Dependencies Yükle

```bash
cd /Users/suloymans2suloymans2/Downloads/JP/skygallery-electron
npm install
```

### 2. Çalıştır

```bash
npm start
```

### 3. Development Mode (Dev Tools ile)

```bash
npm run dev
```

## 📦 Build (Production)

### macOS
```bash
npm run build:mac
```
→ `dist/Sky Gallery-1.0.0.dmg`

### Windows
```bash
npm run build:win
```
→ `dist/Sky Gallery Setup 1.0.0.exe`

### Linux
```bash
npm run build:linux
```
→ `dist/skygallery-1.0.0.AppImage`

## 🎨 Özellikler

- ✅ Login/Signup
- ✅ Gallery preview
- ✅ Photo upload
- ✅ Screener panel (pending photos)
- ✅ Accept/Reject photos
- ✅ Modern dark theme UI

## 📁 Proje Yapısı

```
skygallery-electron/
├── main.js          # Electron main process (backend)
├── preload.js       # Bridge (güvenlik)
├── renderer.js      # Frontend logic
├── index.html       # UI
├── styles.css       # Stiller
├── package.json     # Dependencies
└── .env            # Supabase config
```

## 🔧 Teknoloji

- **Electron** - Desktop framework
- **Supabase** - Backend (database + storage)
- **Vanilla JS** - Frontend (React/Vue yok, sade JS)

## ⚡ Performans

- **Başlangıç**: ~2-3 saniye (Electron normal)
- **Memory**: ~150-200 MB (Electron normal)
- **Binary**: ~100-150 MB (Electron normal)

## 🎯 Cursor Gibi!

- ✅ Modern UI
- ✅ Native görünüm
- ✅ Cross-platform
- ✅ Profesyonel

## 📝 Notlar

- SQL schema çalıştırıldı mı? (`supabase_complete_setup.sql`)
- Storage bucket `photos` oluşturuldu mu?
- `.env` dosyası var mı?
