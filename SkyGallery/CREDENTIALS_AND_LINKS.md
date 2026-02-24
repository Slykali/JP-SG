# SkyGallery – Bağlantılar, Giriş ve Build

## Admin (ejesulosuloeje@gmail.com)

- **İlk giriş:** Seed ile oluşturulan admin hesabı:
  - **Kullanıcı adı:** `admin`
  - **E-posta:** `ejesulosuloeje@gmail.com`
  - **Varsayılan şifre:** `SkyGallery_Admin2025!` (ilk girişten sonra Ayarlar’dan değiştirin)
- Aynı e-posta ile **kayıt olan** her kullanıcı otomatik **admin** rolü alır.

## Screener (moderasyon) girişi

- **Kullanıcı adı:** `screener`  
- **Şifre:** `SkyGallery_Screener23!`  

Screener kullanıcısı seed’de oluşturulur. Şifreyi **uygulama üzerinden** değiştirmek için: Admin girişi yap → **Admin** → **Screener** sekmesi → yeni şifre yazıp “Screener şifresini ayarla” veya “Geçici şifre oluştur” (ekranda çıkan şifreyi screener ile paylaşın).

---

## Supabase SQL

Supabase’te şemayı kurmak için proje kökündeki şu dosyayı kullanın:

- **Dosya:** `skygallery_supabase_release.sql`  

**Nasıl çalıştırılır:**  
Supabase Dashboard → SQL Editor → “New query” → dosyanın içeriğini yapıştırın → Run.

Bu dosya, Prisma şemasıyla uyumlu PostgreSQL tablolarını (User ile email/passwordHash, Photo, Aircraft, Tag, Comment, Like, ModerationDecision, Report vb.) oluşturur. Admin/screener kullanıcıları backend seed veya uygulama üzerinden eklenir.

---

## Sosyal / İletişim (frontend: `src/lib/constants.ts`)

- **Discord:** https://discord.gg/AJG8nNBug7  
- **E-posta:** info@skygallery.com.tr  
- **Instagram:** https://www.instagram.com/skygallery_official/  

Bu linkleri değiştirmek için `SkyGallery/src/lib/constants.ts` içindeki `APP` objesini düzenleyin.

---

## Build (dmg / exe)

- **macOS dmg:** `npm run tauri build` → `src-tauri/target/release/bundle/dmg/SkyGallery_1.0.0_x64.dmg`
- **Windows exe:** Aynı komutu Windows’ta çalıştırın → `src-tauri/target/release/bundle/` altında installer/exe.
- Detay: `BUILD.md`
