# 🚀 SQL Kurulum - Tek Seferde

## ✅ Hata Çözüldü!

Trigger hatası düzeltildi. Artık güvenle çalıştırabilirsin.

## 📝 Kurulum Adımları

### 1. Supabase SQL Editor'a Git

1. https://supabase.com/dashboard
2. Projeni seç
3. **SQL Editor** (sol menü)
4. **New Query** tıkla

### 2. SQL Dosyasını Çalıştır

**İki seçenek var:**

#### Seçenek A: Temiz Kurulum (Önerilen)
`setup_backend_complete.sql` dosyasını kullan
- Eski tabloları siler
- Yeniden oluşturur
- Hata vermez

#### Seçenek B: Güncelleme
`skygallery_schema.sql` dosyasını kullan
- Mevcut tabloları korur
- Sadece eksikleri ekler

### 3. SQL'i Çalıştır

1. Dosyayı aç
2. **TÜM kodu kopyala**
3. SQL Editor'e **yapıştır**
4. **Run** butonuna tıkla

✅ **Tamamlandı!**

## 🔒 Güvenlik

- ✅ Row Level Security aktif
- ✅ Service role key gizli
- ✅ Tüm veriler şifreli
- ✅ Storage URL'leri keşfedilemez

## ✅ Kontrol

SQL çalıştırdıktan sonra:

```sql
SELECT COUNT(*) FROM photos;
```

`0` dönmeli (boş tablo = başarılı).

## 🎉 Hazır!

Artık desktop app'i çalıştırabilirsin!
