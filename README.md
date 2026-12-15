<p align="center">
  <a href="https://kararsizim-sigma-sable.vercel.app"><img src="docs/banner.png" alt="Kararsızım: Sor, başkaları karar versin" width="100%"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-5AA9FF" alt="Python 3.13">
  <img src="https://img.shields.io/badge/Django-6.1-2FCF9A" alt="Django 6.1">
  <img src="https://img.shields.io/badge/PostgreSQL-Supabase-C084FF" alt="PostgreSQL, Supabase">
  <img src="https://img.shields.io/badge/Yay%C4%B1n-Vercel-FF7A6B" alt="Vercel">
  <img src="https://img.shields.io/badge/Durum-Prototip-FFC933" alt="Durum: prototip">
</p>

<h3 align="center">
  <a href="https://kararsizim-sigma-sable.vercel.app">Siteyi aç ve oy ver</a>
</h3>

Bugün sinemaya mı gitsem, restorana mı? Saçımı kestirsem pişman olur muyum? Bazen karar veremezsin ve birinin "şunu yap" demesini istersin.

**Kararsızım** tam bunun için: sorunu yazarsın, 2 ile 5 arası seçenek eklersin, gerisine başkaları karar verir. Oy vermek için üye olmak gerekmez.

<p align="center">
  <img src="docs/home.png" alt="Ana sayfa: anketler ve oy verilmiş anketlerin renkli sonuçları" width="100%">
</p>

## İçindekiler

- [Nasıl kullanılır?](#nasıl-kullanılır)
- [Özellikler](#özellikler)
- [Nasıl çalışıyor?](#nasıl-çalışıyor)
- [Kendi bilgisayarında çalıştır](#kendi-bilgisayarında-çalıştır)
- [Proje yapısı](#proje-yapısı)
- [Güvenlik ve gizlilik](#güvenlik-ve-gizlilik)
- [Sırada ne var?](#sırada-ne-var)

## Nasıl kullanılır?

<p align="center">
  <img src="docs/mobile.png" alt="Mobil görünüm: oy vermeden önce, oy verdikten sonra ve anket oluşturma formu" width="100%">
</p>

1. **Oy ver.** Bir seçeneğe dokun. Kutular oy oranı kadar renkle dolar ve sonucu görürsün.
2. **Üye ol.** Soru sormak için e-posta, kullanıcı adı ve parola yeter.
3. **Sor.** Sorunu ve seçeneklerini yaz, yayınla, linkini paylaş.
4. **Sonucu izle.** Kendi anketlerin "Anketlerim" sayfasında durur.

## Özellikler

| | |
|---|---|
| **Üyeliksiz oylama** | Linki açan herkes oy verebilir. |
| **Tarafsız sonuçlar** | Yüzdeler ancak oy verdikten sonra görünür, kimse çoğunluğa bakıp oy vermez. |
| **Kişi başı tek oy** | Kural veritabanı seviyesinde korunur. |
| **Gizli e-posta** | Anketlerde yalnızca kullanıcı adı görünür. |
| **Mobil öncelikli** | 360 piksel genişlikten masaüstüne kadar çalışır. |
| **JavaScript'siz de çalışır** | JavaScript varsa oy, sayfa yenilenmeden gider. Yoksa normal form devreye girer. |
| **Erişilebilir** | Klavyeyle kullanılabilir, azaltılmış hareket tercihine uyar. |
| **Yönetim paneli** | Uygunsuz anketler silinmeden gizlenebilir. |

## Nasıl çalışıyor?

Ayrı bir frontend yok. Sayfaları Django üretir, küçük JavaScript dosyaları yalnızca deneyimi akıcılaştırır.

```mermaid
flowchart LR
    A[Tarayıcı] -->|sayfa ve oy istekleri| B[Django, Vercel üzerinde]
    A -->|CSS, JS, görseller| C[Vercel CDN]
    B -->|SQL| D[(PostgreSQL, Supabase)]
```

Bir oy verildiğinde:

```mermaid
sequenceDiagram
    participant T as Tarayıcı
    participant D as Django
    participant V as Veritabanı
    T->>D: Seçilen seçenek
    D->>V: Oyu kaydet
    alt İlk oy
        V-->>D: Kaydedildi
        D-->>T: Güncel sonuçlar
    else Daha önce oy verilmiş
        V-->>D: Benzersizlik kısıtı reddetti
        D-->>T: "Bu ankete zaten oy verdin."
    end
```

**Neden önce kontrol edip sonra kaydetmiyor?** Aynı anda gelen iki istek kontrolü birlikte geçebilirdi. Bunun yerine veritabanındaki iki benzersizlik kısıtı (anket + ziyaretçi, anket + üye) son sözü söyler.

**Üye olmayan biri nasıl tanınıyor?** İlk oyunda tarayıcısına imzalı ve rastgele bir kimlik çerezi yazılır. Bu yüzden çerezlerini silen biri tekrar oy verebilir. Kolay oy verebilmek için bilinçli bir tercih.

**Kullanılan teknolojiler:** Python, Django, PostgreSQL, HTML, CSS ve framework'süz JavaScript. Kurulacak bir frontend paketi veya derleme adımı yok.

## Kendi bilgisayarında çalıştır

Python 3.12 veya üstü gerekir. Veritabanı kurmana gerek yok, yerelde SQLite kullanılır.

```bash
git clone https://github.com/FundaKayaturk/Kararsizim.git
cd Kararsizim

python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env
python manage.py migrate
python manage.py seed_demo         # isteğe bağlı: örnek anketler ve oylar
python manage.py runserver
```

Site `http://127.0.0.1:8000` adresinde açılır.

| Komut | Ne yapar? |
|---|---|
| `python manage.py test` | Testleri çalıştırır |
| `python manage.py createsuperuser` | Yönetici hesabı oluşturur |
| `python manage.py seed_demo` | 3 örnek kullanıcı, 15 anket ve rastgele oylar ekler |

Yönetim paneli `/yonetim/` adresindedir, e-posta ve parolayla girilir.

<details>
<summary><b>Ortam değişkenleri</b></summary>

<br>

| Değişken | Yerelde | Canlıda |
|---|---|---|
| `SECRET_KEY` | `.env.example` içindeki değer yeterli | Uzun ve rastgele olmalı, örnek değer kabul edilmez |
| `DEBUG` | `True` | Tanımlama |
| `DATABASE_URL` | Boş bırak, SQLite kullanılır | PostgreSQL bağlantı adresi |
| `ALLOWED_HOSTS` | Boş bırak | Özel alan adın varsa, virgülle ayır |

Kendi kopyanı yayınlamak istersen adımlar [`ASAMALAR.md`](ASAMALAR.md) dosyasının 6. aşamasında.

</details>

## Proje yapısı

```
accounts/     kayıt, giriş ve kullanıcı modeli
polls/        anketler; oylama kurallarının tamamı voting.py içinde
templates/    sayfalar
static/       stil ve JavaScript
config/       Django ayarları
```

- [`CLAUDE.md`](CLAUDE.md): ürün kuralları, veri modeli ve tasarım kararları
- [`ASAMALAR.md`](ASAMALAR.md): projenin aşama aşama nasıl geliştirildiği

Proje, Claude ile birlikte aşama aşama geliştirildi.

## Güvenlik ve gizlilik

- E-postalar herkese açık hiçbir sayfada yer almaz, bunu testler de denetler.
- Oylarla birlikte IP adresi kaydedilmez.
- Parolalar düz metin olarak değil, Django'nun parola özetleme sistemiyle saklanır.
- Bir güvenlik açığı bulursan lütfen herkese açık bir issue'da ayrıntı paylaşma, önce proje sahibine ulaş.

## Sırada ne var?

- [ ] Parola sıfırlama ve e-posta doğrulama
- [ ] Giriş ve oylama için deneme sınırı
- [ ] Anket şikayet etme
- [ ] Gizlilik metni ve hesap silme
- [ ] Popüler anketler sıralaması

Fikrin veya bulduğun bir hata varsa [issue açabilirsin](https://github.com/FundaKayaturk/Kararsizim/issues).
