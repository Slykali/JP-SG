# 📊 Sky Gallery - Storage Limits

## 🎯 Fotoğraf Kapasitesi

### Supabase Limitleri

**Free Tier (Ücretsiz):**
- **Storage:** 1 GB
- **Fotoğraf Sayısı:** ~3,000-5,000 fotoğraf
- **Hesaplama:** 
  - Her fotoğraf ~200-500 KB (1280x853, quality 95)
  - 1 GB = 1,000,000 KB
  - 1,000,000 / 300 KB = **~3,300 fotoğraf**

**Pro Tier ($25/ay):**
- **Storage:** 100 GB
- **Fotoğraf Sayısı:** ~200,000-330,000 fotoğraf
- **Hesaplama:**
  - 100 GB = 100,000,000 KB
  - 100,000,000 / 300 KB = **~330,000 fotoğraf**

**Team Tier ($599/ay):**
- **Storage:** 200 GB
- **Fotoğraf Sayısı:** ~660,000 fotoğraf

### Uygulama Ayarları

- **Fotoğraf Boyutu:** Otomatik resize ediliyor
  - Max genişlik: 1280px
  - Max yükseklik: 853px
  - Quality: 95%
  - Format: JPEG

- **Ortalama Dosya Boyutu:** ~200-500 KB (resize edilmiş)

### 📈 Gerçek Kullanım

**1,000 fotoğraf için:**
- Storage: ~300 MB
- Free tier'da rahatça çalışır ✅

**10,000 fotoğraf için:**
- Storage: ~3 GB
- Pro tier gerekir ⚠️

**100,000 fotoğraf için:**
- Storage: ~30 GB
- Pro tier'da rahatça çalışır ✅

## 🔢 Limit Yok!

**Uygulamada fotoğraf sayısı limiti YOK:**
- ✅ SQL schema'da limit yok
- ✅ Kodda limit yok
- ✅ Sadece Supabase storage limiti var

## 💡 Öneriler

1. **Küçük projeler için:** Free tier yeterli (3,000+ fotoğraf)
2. **Orta projeler için:** Pro tier önerilir (100,000+ fotoğraf)
3. **Büyük projeler için:** Team tier veya custom plan

## 🎯 Sonuç

**Maksimum fotoğraf sayısı = Supabase storage limitine bağlı**

- Free: ~3,000 fotoğraf
- Pro: ~330,000 fotoğraf
- Team: ~660,000 fotoğraf

**Not:** Fotoğraflar otomatik resize edildiği için dosya boyutları küçük kalıyor! 🚀
