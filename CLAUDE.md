# Kararsızım

Kararsız kalan kişinin soru sorup 2-5 seçenek eklediği, diğer herkesin oy verdiği anket sitesi.
Örnek: "Bugün sinemaya mı gitsem, restorana mı?"

Hedef şu an **çalışan bir prototip**. Bu dosya projenin tek doğru kaynağıdır. Geliştirme sırası `ASAMALAR.md` içindedir.

## Çalışma kuralları

- Yalnızca istenen aşamayı yap, sonraki aşamanın işine başlama.
- En basit çözümü seç. Aşağıdaki teknoloji listesinde olmayan bir paket gerekiyorsa önce sor.
- Bu dosyadaki bir kuralla çelişen bir istek gelirse çelişkiyi söyle. Karar değişirse bu dosyayı da güncelle.
- Kod, değişken ve dosya adları İngilizce; arayüz metinleri, hata mesajları ve URL'ler Türkçe.
- Kullanıcıya "sen" diye hitap et. Metinler kısa ve samimi olsun.
- Her aşamanın sonunda `python manage.py check` ve `python manage.py test` hatasız geçmeli.
- Gizli bilgileri (parola, `SECRET_KEY`, bağlantı adresi) koda, commit'e veya sohbete yazma. Üretim veritabanında komutları kullanıcı kendisi çalıştırır.

## Teknolojiler

| Katman | Seçim |
|---|---|
| Dil | Python 3.13 (`.python-version` dosyasında `3.13`) |
| Backend | Django 6.1 |
| Veritabanı | Yerelde SQLite, canlıda Supabase PostgreSQL |
| Frontend | Django template + düz CSS + düz JavaScript, build adımı yok |
| Yayın | Vercel |

`requirements.txt`:

```
Django>=6.1,<6.2
psycopg[binary]>=3.2
dj-database-url
python-dotenv
```

**Supabase yalnızca PostgreSQL olarak kullanılır.** Üyelik ve oturum Django'nun kendi auth sistemiyle yapılır. Supabase Auth, Supabase JS istemcisi ve Data API kullanılmaz.

## Kapsam

Prototipte var:

- Kayıt, giriş, çıkış
- Anket oluşturma (üyelere özel), anket silme (yalnızca sahibi)
- Tüm anketleri listeleme ve detayını görme (herkes)
- Oy verme (herkes, üyeliksiz dahil) ve sonuçları görme
- "Anketlerim" sayfası
- Django admin ile yönetim

Prototipte yok, istenmeden ekleme: takip, yorum, beğeni, bildirim, profil sayfası, kategori, arama, görsel yükleme, anket süresi, anket düzenleme, oy değiştirme, sosyal giriş, e-posta doğrulama, parola sıfırlama, karanlık tema.

## İş kuralları

### Üyelik
- Kayıtta e-posta, kullanıcı adı ve parola istenir. Giriş e-posta + parola ile yapılır.
- Kullanıcı adı 3-20 karakterdir; yalnızca `A-Z a-z 0-9 _`. Büyük/küçük harf farkı gözetmeden benzersizdir (`Ali` varsa `ali` alınamaz).
- E-posta küçük harfe çevrilerek saklanır ve benzersizdir.
- Kayıt başarılı olunca oturum otomatik açılır.
- **E-posta hiçbir herkese açık sayfada, HTML kaynağında veya JSON yanıtında yer alamaz.** Şablonlarda yazar için her zaman `poll.author.username` kullan.

### Anket
- Soru zorunlu, 5-160 karakter. Açıklama isteğe bağlı, en fazla 300 karakter.
- En az 2, en fazla 5 seçenek. Her seçenek 1-80 karakter.
- Baştaki ve sondaki boşluklar kırpılır, boş seçenekler yok sayılır. Kalanlar büyük/küçük harf farkı gözetmeden birbirinden farklı olmalı.
- Bu kurallar **sunucuda** doğrulanır. JavaScript kontrolü yalnızca kolaylıktır.
- Anket ve seçenekleri tek `transaction.atomic()` içinde kaydedilir.
- Yayınlanan anket düzenlenemez. Sahibi onay vererek silebilir.
- `is_hidden=True` olan anket listelerde görünmez, detayı ve oylaması 404 döner. Yalnızca admin panelinden değiştirilir.

### Oylama
- Herkes her ankete bir kez oy verir. Anket sahibi de oy verebilir. Oy kesindir, değiştirilemez.
- Ziyaretçi, imzalı `visitor_id` çereziyle (UUID) tanınır: `set_signed_cookie`, 1 yıl, `HttpOnly`, `SameSite=Lax`, canlıda `Secure`. Çerez yalnızca ilk oyda oluşturulur. Bozuk veya imzası geçersiz çerez yok sayılır.
- `visitor_id` **her oyda** kaydedilir. Giriş yapılmışsa `user` da kaydedilir. Böylece üyeliksiz oy verip sonra giriş yapan kişi ikinci kez oy veremez.
- "Oy vermiş mi" kontrolü: ankette bu `visitor_id` **veya** bu `user` ile bir oy varsa evet.
- Tekrarı asıl engelleyen veritabanı kısıtlarıdır. Oyu `transaction.atomic()` içinde kaydet, `IntegrityError` gelirse "Bu ankete zaten oy verdin" göster, 500 dönme.
- Gelen seçenek mutlaka `poll.options` içinden aranır. Başka ankete ait seçenek kabul edilmez.
- IP adresi kaydedilmez.
- Bilinen sınır: çerezini silen kişi tekrar oy verebilir, aynı tarayıcıyı paylaşan iki kişi bir ankete tek oy verir. Prototip için kabul edildi.

### Sonuçlar
- Oy vermeden önce yalnızca toplam oy sayısı görünür. Seçenek bazında sayılar HTML kaynağına da **yazılmaz**.
- Oy verdikten sonra her seçeneğin yüzdesi, oy sayısı ve kişinin kendi seçimi görünür.
- Anket sahibi sonuçları oy vermeden de görür.
- Yüzde tam sayıya yuvarlanır, oy yoksa %0'dır. Toplamın %99 veya %101 çıkması sorun değil.

## Veri modeli

Özel kullanıcı modeli **ilk migration'dan önce** kurulmalıdır (`AUTH_USER_MODEL = "accounts.User"`).

`accounts/models.py`:

```python
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower


class User(AbstractUser):
    username = models.CharField(
        "kullanıcı adı",
        max_length=20,
        validators=[RegexValidator(
            r"^[A-Za-z0-9_]{3,20}\Z",
            "3-20 karakter; harf, rakam ve alt çizgi kullanabilirsin.",
        )],
    )
    email = models.EmailField("e-posta", unique=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("username"),
                name="user_username_ci_unique",
                violation_error_message="Bu kullanıcı adı alınmış.",
            )
        ]

    def save(self, *args, **kwargs):
        self.email = self.email.lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username
```

Giriş formu da e-postayı küçük harfe çevirmelidir.

`polls/models.py`:

```python
from django.conf import settings
from django.db import models


class Poll(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="polls")
    question = models.CharField("soru", max_length=160)
    description = models.CharField("açıklama", max_length=300, blank=True)
    is_hidden = models.BooleanField("gizli", default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at", "-id"]


class Option(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options")
    text = models.CharField("seçenek", max_length=80)
    position = models.PositiveSmallIntegerField()  # 1-5, seçeneğin rengini de belirler

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["poll", "position"], name="option_poll_position_unique"),
            models.CheckConstraint(condition=models.Q(position__range=(1, 5)), name="option_position_1_5"),
        ]


class Vote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="votes")
    option = models.ForeignKey(Option, on_delete=models.CASCADE, related_name="votes")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name="votes"
    )
    visitor_id = models.UUIDField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["poll", "visitor_id"], name="vote_poll_visitor_unique"),
            models.UniqueConstraint(fields=["poll", "user"], name="vote_poll_user_unique"),
        ]
```

Oy sayıları ayrı bir alanda tutulmaz, `Count` ile hesaplanır. Liste sayfasında `select_related("author")` ve `prefetch_related("options")` kullan; sorgu sayısı anket sayısıyla artmamalı.

## Sayfalar

| URL | Yöntem | Kim | İş |
|---|---|---|---|
| `/` | GET | Herkes | Anketler, en yeni üstte, sayfa başına 12 |
| `/anket/<id>/` | GET | Herkes | Detay, oylama veya sonuç |
| `/anket/<id>/oy/` | POST | Herkes | Oy ver |
| `/anket/yeni/` | GET, POST | Üye | Anket oluştur |
| `/anket/<id>/sil/` | POST | Sahibi | Anketi sil |
| `/anketlerim/` | GET | Üye | Kendi anketleri |
| `/kayit/`, `/giris/` | GET, POST | Ziyaretçi | Üyelik |
| `/cikis/` | POST | Üye | Çıkış |
| `/yonetim/` | - | Admin | Django admin |

- Üye olmayan biri "Anket oluştur"a basarsa `/giris/?next=/anket/yeni/` sayfasına gider. Giriş veya kayıt sonrası oraya döner. Kayıt bağlantısı `next` değerini korur.
- `next` değeri `url_has_allowed_host_and_scheme` ile doğrulanır.
- Veri değiştiren her istek POST'tur ve CSRF korumalıdır. Başkasının anketini silme denemesi 404 döner.

**Oylama akışı:** Oylama JavaScript olmadan da çalışan normal bir formdur (POST, sonra yönlendirme). JavaScript varsa form `fetch` ile gönderilir, sunucu aynı sonuç parçasının HTML'ini (`polls/_poll_body.html`) döner ve kart sayfa yenilenmeden güncellenir. Kullanıcı ana sayfadaki karttan da detay sayfasından da oy verebilir.

## Klasör yapısı

```
config/              settings.py, urls.py, wsgi.py
accounts/            kullanıcı modeli, formlar, görünümler, testler
polls/               anket modelleri, formlar, görünümler, testler
                     voting.py: oylama ve sonuç kuralları
templates/
  base.html
  _field.html        etiket, alan, yardım metni ve hata
  accounts/          login.html, signup.html
  polls/             list.html, detail.html, create.html, mine.html
                     _poll_grid.html, _poll_card.html, _poll_body.html, _option.html, _poll_meta.html
  404.html, 403_csrf.html, 500.html
static/
  favicon.svg
  css/style.css
  js/vote.js, poll-form.js
manage.py  requirements.txt  .python-version  .env.example  .gitignore  vercel.json
```

## Ayarlar

- Site adı tek yerde durur: `SITE_NAME = "Kararsızım"`. Şablonlara context processor ile verilir, başka yere elle yazılmaz.
- `LANGUAGE_CODE = "tr"`, `TIME_ZONE = "Europe/Istanbul"`, `USE_TZ = True`, `<html lang="tr">`.
- `.env` dosyası `python-dotenv` ile `settings.py` içinde okunur. Gerçek ortam değişkenleri `.env`'den önceliklidir.

| Değişken | Yerel | Canlı |
|---|---|---|
| `SECRET_KEY` | herhangi bir değer | uzun, rastgele, yalnızca Vercel'de |
| `DEBUG` | `True` | tanımlama (varsayılan `False`) |
| `DATABASE_URL` | boş (SQLite) | Supabase **Transaction pooler**, port 6543 |
| `ALLOWED_HOSTS` | boş | özel alan adı varsa, virgülle ayrılmış |

```python
DATABASE_URL = os.environ.get("DATABASE_URL")
if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(DATABASE_URL, conn_max_age=0, ssl_require=True)
    }
    # Supabase transaction pooler için gerekli
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
elif os.environ.get("VERCEL"):
    raise ImproperlyConfigured("DATABASE_URL tanımlı değil.")
else:
    DATABASES = {
        "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
    }
```

- `DEBUG=False` iken `SECRET_KEY` yoksa veya `.env.example` içindeki örnek değerse uygulama açılmaz.
- `ALLOWED_HOSTS`: `localhost`, `127.0.0.1`, `.vercel.app` ve ortam değişkenindekiler.
- `DEBUG=False` iken: `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`, `SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE` ve `ManifestStaticFilesStorage`.
- `CSRF_TRUSTED_ORIGINS` içine `https://*.vercel.app` **ekleme**; başkalarının Vercel sitelerine de güvenmiş olursun.
- `STATIC_URL = "/static/"`, `STATICFILES_DIRS = [BASE_DIR / "static"]`, `STATIC_ROOT = BASE_DIR / "staticfiles"`.

## Vercel

- Vercel `manage.py` dosyasını bulup Django'yu otomatik tanır. Eski anlatımlardaki `builds`, `routes` ve `build_files.sh` **kullanılmaz**.
- `STATIC_ROOT` tanımlı olduğu için `collectstatic` otomatik çalışır ve dosyalar CDN'den sunulur. WhiteNoise gerekmez.
- `settings.py` içinde yalnızca `WSGI_APPLICATION` olsun, `ASGI_APPLICATION` tanımlama.
- Dosya sistemi kalıcı değildir: diske yazma, SQLite'ı canlıda kullanma.
- Migration build sırasında çalıştırılmaz, deploy öncesi elle yapılır.
- İlk tablolar canlıda kuruldu (15 Aralık 2026) ve `django_migrations` tablosuna işlendi. Supabase'in `anon` ve `authenticated` rollerinin `public` şemasındaki tablolara erişimi kapalı, RLS açık. Django tablo sahibi olarak bağlandığı için etkilenmez; bu ayarları geri açma.
- `vercel.json` yalnızca bölgeyi belirler (Supabase projesi İrlanda'da, eu-west-1; ikisi yakın olmalı):

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "regions": ["dub1"]
}
```

## Arayüz

Genç, neşeli ve temiz. **Renk seçeneklere aittir:** sayfa sakin ve açık kalır, canlılığı anketlerin içindeki seçenekler verir. Bir seçenek formda, kartta ve sonuçta hep aynı renktedir.

```css
:root {
  --bg: #F3F7FF;
  --surface: #FFFFFF;
  --ink: #17213A;
  --muted: #55607A;
  --line: #DCE4F5;
  --primary: #2B4BFF;        /* üstünde beyaz yazı */
  --primary-hover: #1E38D1;
  --danger: #C62828;

  /* seçenek renkleri: position 1-5 */
  --o1: #FF7A6B;  --o1-tint: #FFE5E1;  /* mercan */
  --o2: #5AA9FF;  --o2-tint: #DFEFFF;  /* mavi */
  --o3: #FFC933;  --o3-tint: #FFF2CC;  /* sarı */
  --o4: #2FCF9A;  --o4-tint: #D6F7EB;  /* yeşil */
  --o5: #C084FF;  --o5-tint: #F1E4FF;  /* mor */
}
```

- Seçenek renklerinin üstündeki yazı her zaman `--ink` olur, beyaz olmaz (okunabilirlik).
- Oy vermeden önce seçenek: açık ton (`tint`) zeminli, tam genişlikte, en az 48px yüksekliğinde buton.
- Oy verdikten sonra: aynı kutunun içi canlı renkle yüzde kadar dolar (yaklaşık 500ms), sağda yüzde ve oy sayısı çıkar. Kişinin seçimi renkle birlikte "Senin oyun" etiketiyle belirtilir. Bu dolma anı sitenin imza hareketidir, başka gösterişli animasyon ekleme.
- Başlıklar `Bricolage Grotesque` (700), metinler `Figtree` (400/600), Google Fonts'tan. Türkçe karakterleri (ğ ş ı İ) kontrol et.
- Liste: mobilde tek sütun, geniş ekranda iki sütun. Detay ve formlar en fazla 640px.
- Kartta soru, açıklama, seçenekler, kullanıcı adı, "3 saat önce" ve toplam oy bulunur.
- Kart köşesi 20px, buton ve seçenek köşesi 14px, ince `--line` çerçeve. Gölge çok hafif veya hiç yok.
- Degrade arka plan, cam efekti ve arayüz ikonu yerine emoji kullanma.
- Önce mobil: 360px genişlikte yatay kaydırma olmamalı.
- Klavyeyle kullanılabilir olmalı, odak çerçevesi görünmeli, form alanlarının `label`'ı olmalı. `prefers-reduced-motion` açıksa animasyon kapanır.

Örnek metinler:

| Yer | Metin |
|---|---|
| Ana sayfa başlığı | Kararsız mısın? Bırak başkaları karar versin. |
| Oluştur butonu | Anket oluştur |
| Formdaki buton | Anketi yayınla |
| Boş liste | Henüz anket yok. İlk soruyu sen sor. |
| Boş Anketlerim | Henüz bir şey sormadın. Aklını kurcalayan ne? |
| Girişe yönlendirme | Anket oluşturmak için giriş yapman gerekiyor. |
| Tekrar oy | Bu ankete zaten oy verdin. |
| Silme onayı | Bu anket ve tüm oyları silinecek. Geri alınamaz. |

## Testler

Django `TestCase` ile en az şunlar:

- Kayıt: geçerli kayıt, aynı e-posta, farklı büyük/küçük harfle aynı kullanıcı adı
- Anket: 1 ve 6 seçenek reddedilir, 2 ve 5 kabul edilir, tekrar eden seçenek reddedilir, üye olmayan oluşturamaz
- Oy: üyeliksiz oy, ikinci oy engeli, üyeliksiz oy sonrası girişle ikinci oy engeli, başka anketin seçeneği reddedilir
- Gizlilik: e-posta hiçbir herkese açık sayfada geçmez, oy vermeden önce seçenek sayıları HTML'de yoktur
- Yetki: başkasının anketi silinemez, gizli anket 404 döner

## Komutlar

```bash
python -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
python manage.py test
```
