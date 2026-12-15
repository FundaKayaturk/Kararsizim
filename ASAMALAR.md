# Kararsızım: geliştirme aşamaları

Kurallar ve ayrıntılar `CLAUDE.md` dosyasındadır. Burada yalnızca sıra ve her aşamada Claude Code'a verilecek prompt var.

## Nasıl kullanılır

1. Boş bir klasör aç, `CLAUDE.md` ve `ASAMALAR.md` dosyalarını içine koy, `git init` çalıştır.
2. Klasörde Claude Code'u başlat ve sıradaki aşamanın promptunu yapıştır.
3. "Kontrol et" listesini tarayıcıda kendin dene. Sorun varsa aynı oturumda düzelttir.
4. Commit at, kutuyu işaretle, `/clear` ile temiz bir oturum açıp sonraki aşamaya geç.

- [x] Aşama 1: İskelet ve görsel temel
- [x] Aşama 2: Üyelik
- [x] Aşama 3: Anket oluşturma ve listeleme
- [x] Aşama 4: Oylama ve sonuçlar
- [x] Aşama 5: Son rötuşlar
- [ ] Aşama 6: Supabase ve Vercel

---

## Aşama 1: İskelet ve görsel temel

```
CLAUDE.md dosyasını oku ve yalnızca Aşama 1'i yap.

- Klasör yapısındaki Django projesini kur: config, accounts, polls.
- settings.py, .env.example, .gitignore, .python-version, requirements.txt ve vercel.json dosyalarını "Ayarlar" ve "Vercel" bölümlerine göre hazırla.
- Özel User modelini ilk migration'dan önce ekle, admin paneline kaydet. Admin adresi /yonetim/ olsun.
- base.html ve style.css dosyalarını "Arayüz" bölümüne göre oluştur: üst menü, buton, form alanı, kart ve mesaj stilleri.
- Ana sayfada şimdilik yalnızca başlık ve boş liste metni görünsün.

Henüz kayıt, giriş ve anket özelliklerini yapma. Sonunda check ve test komutlarını çalıştır, projeyi nasıl açacağımı kısaca yaz.
```

**Kontrol et**
- `http://127.0.0.1:8000` açılıyor, yazı tipi ve renkler doğru.
- `python manage.py createsuperuser` ile açtığın hesap `/yonetim/` adresine girebiliyor.
- `.env` ve `db.sqlite3` git'e eklenmiyor.

---

## Aşama 2: Üyelik

```
CLAUDE.md dosyasını oku ve yalnızca Aşama 2'yi yap: kayıt, giriş ve çıkış.

- "Üyelik" iş kurallarının tamamını uygula.
- Kayıt sonrası oturumu otomatik aç. next parametresini güvenli şekilde koru.
- Üst menü duruma göre değişsin: ziyaretçide "Giriş yap" ve "Üye ol", üyede kullanıcı adı ve "Çıkış".
- Hata mesajları Türkçe olsun ve ilgili alanın altında görünsün.
- Üyelik testlerini yaz ve çalıştır.
```

**Kontrol et**
- Kayıt olunca giriş yapılmış oluyorsun.
- `Ali` varken `ali` ile kayıt olunamıyor.
- E-postayı büyük harfle yazınca da giriş çalışıyor.
- Menüde e-posta değil kullanıcı adı görünüyor.

---

## Aşama 3: Anket oluşturma ve listeleme

```
CLAUDE.md dosyasını oku ve yalnızca Aşama 3'ü yap: anket oluşturma, listeleme, detay, silme ve Anketlerim.

- Poll, Option ve Vote modellerini dosyadaki haliyle ekle, admin paneline kaydet.
- Anket formu 2 seçenekle açılsın. JavaScript ile 5'e kadar seçenek eklenip çıkarılabilsin, her satır kendi rengini göstersin.
- Doğrulama hatasında kullanıcının yazdıkları kaybolmasın.
- Ana sayfada kartlar ve sayfalama olsun.
- Seçenekler şimdilik görünsün ama oy verilemesin.
- Geliştirme için örnek veri ekleyen "seed_demo" yönetim komutu yaz: 3 kullanıcı, 15 anket. DEBUG kapalıyken çalışmayı reddetsin.
- Anket, yetki ve e-posta gizliliği testlerini yaz ve çalıştır.
```

**Kontrol et**
- Çıkış yapmışken "Anket oluştur" girişe götürüyor, giriş sonrası forma dönüyorsun.
- 1 seçenekle veya aynı iki seçenekle yayınlanamıyor.
- 6. seçenek eklenemiyor.
- Başkasının anketinde silme butonu yok.

---

## Aşama 4: Oylama ve sonuçlar

```
CLAUDE.md dosyasını oku ve yalnızca Aşama 4'ü yap: oylama ve sonuç gösterimi.

- "Oylama" ve "Sonuçlar" iş kurallarının tamamını uygula.
- Önce JavaScript olmadan çalışan formu yap, sonra vote.js ile sayfa yenilenmeden güncellemeyi ekle.
- Oy verme ana sayfadaki kartlarda da detay sayfasında da çalışsın.
- Sonuç çubuklarının dolma animasyonunu ekle.
- Ağ hatasında kullanıcıya mesaj göster ve tekrar denemesine izin ver.
- Oy ve sonuç gizliliği testlerini yaz ve çalıştır. Liste sayfasının sorgu sayısının anket sayısıyla artmadığını da test et.
```

**Kontrol et**
- Gizli pencerede üyeliksiz oy verebiliyorsun, sayfayı yenileyince sonuç duruyor.
- Aynı pencerede giriş yapıp aynı ankete tekrar oy veremiyorsun.
- Oy vermeden önce sayfa kaynağında seçenek sayıları yok.
- Tarayıcıda JavaScript kapalıyken de oy verilebiliyor.

---

## Aşama 5: Son rötuşlar

```
CLAUDE.md dosyasını oku ve yalnızca Aşama 5'i yap. Yeni özellik ekleme.

- Bütün sayfaları "Arayüz" bölümüyle karşılaştır, farkları düzelt.
- 360px, 768px ve 1280px genişlikte kontrol et. Uzun soru, uzun seçenek ve boşluksuz uzun kelime taşmamalı.
- Boş liste, hata, 404 ve 500 sayfalarını tamamla.
- Klavye kullanımı, odak görünümü, form etiketleri ve prefers-reduced-motion desteğini kontrol et.
- Sayfa başlıklarını, açıklama meta etiketini ve favicon'u ekle.
- Kısa bir README.md yaz.

Bulduğun ve düzelttiğin sorunları kısa bir liste halinde ver.
```

**Kontrol et**
- Siteyi kendi telefonunda veya tarayıcının mobil görünümünde baştan sona kullan.
- Bir arkadaşına göster. Hiç anlatmadan oy verebiliyor mu?

---

## Aşama 6: Supabase ve Vercel

### Önce sen yap: Supabase

1. Supabase'de yeni proje aç, bölge olarak **İrlanda (eu-west-1)** seç (`vercel.json` içindeki `dub1` ile aynı yer), veritabanı parolasını sakla.
2. Proje ayarlarından **Data API'yi kapat**. Bu uygulama onu kullanmıyor; açık kalırsa Django tabloların (e-postalar dahil) dışarıdan okunabilir hale gelebilir.
3. **Connect** penceresinden iki adresi al:
   - **Session pooler** (port 5432): migration için
   - **Transaction pooler** (port 6543): Vercel için
4. Parolada `@ : / #` gibi karakterler varsa adres içinde URL kodlaması gerekir (`@` yerine `%40`). En kolayı yalnızca harf ve rakamdan oluşan uzun bir parola seçmek.

### Sonra Claude Code'a ver

```
CLAUDE.md dosyasını oku ve projeyi Aşama 6 için canlıya hazırla.

- settings.py ve vercel.json dosyalarını "Ayarlar" ve "Vercel" bölümleriyle karşılaştır.
- DEBUG=False ve geçici bir SECRET_KEY ile "python manage.py check --deploy" ve "collectstatic" komutlarını çalıştır. Uyarıları açıkla, gerçekten gerekli olanları düzelt.
- Git geçmişinde gizli bilgi olmadığını kontrol et.

Canlı veritabanına bağlanma, deploy etme ve benden parola isteme. O adımları ben yapacağım.
```

### Son olarak sen yap: yayın

1. Migration'ı ve admin hesabını **Session pooler** adresiyle, kendi terminalinde oluştur:

   ```powershell
   # Windows PowerShell
   $env:DATABASE_URL="SESSION_POOLER_ADRESI"
   python manage.py migrate
   python manage.py createsuperuser
   Remove-Item Env:DATABASE_URL
   ```

   ```bash
   # macOS / Linux
   export DATABASE_URL="SESSION_POOLER_ADRESI"
   python manage.py migrate
   python manage.py createsuperuser
   unset DATABASE_URL
   ```

2. `SECRET_KEY` üret:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
   ```

3. Projeyi GitHub'a gönder, Vercel'de **Add New > Project** ile içe aktar.
4. Vercel'de ortam değişkenlerini ekle: `SECRET_KEY` ve `DATABASE_URL` (**Transaction pooler** adresi). `DEBUG` ekleme.
5. Deploy et.

Önizleme (preview) yayınları da aynı veritabanını kullanır. Sonradan modeller değişirse önce 1. adımdaki `migrate` komutunu çalıştır, sonra deploy et.

**Kontrol et**
- Canlı adreste stiller yükleniyor.
- Kayıt, anket oluşturma ve gizli pencereden oy verme çalışıyor.
- `/yonetim/` açılıyor.

**Sık karşılaşılan sorunlar**

| Belirti | Bak |
|---|---|
| 500 hatası | Vercel'de projenin Logs sekmesi |
| `DATABASE_URL tanımlı değil` | Ortam değişkenini ekledikten sonra yeniden deploy et |
| Veritabanına bağlanamıyor | Direct connection değil pooler adresi mi, parola kodlanmış mı |
| `relation ... does not exist` | Canlı veritabanında `migrate` çalıştırılmamış |
| `DisallowedHost` | Özel alan adını `ALLOWED_HOSTS` değişkenine ekle |

---

## Prototipten sonra

Siteyi tanımadığın kişilere duyurmadan önce:

- Parola sıfırlama ve e-posta doğrulama (bir e-posta servisi gerekir)
- Kayıt ve oy için istek sınırı, bot koruması
- Anket şikayet etme
- Gizlilik / KVKK aydınlatma metni ve hesap silme (e-posta topluyorsun)

Sonraki özellik fikirleri: popüler anketler sıralaması, anket süresi, paylaşım görseli, kategoriler, arama, görselli seçenekler.
