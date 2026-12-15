# Kararsızım

Kararsız kaldığın konuyu sor, 2-5 seçenek ekle, başkaları oylasın.

Django ile yazıldı. Yerelde SQLite, canlıda Supabase PostgreSQL kullanır ve Vercel'de yayınlanır.

## Yerelde çalıştırma

Python 3.12 veya üstü gerekir.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo         # isteğe bağlı: örnek anketler ve oylar
python manage.py runserver
```

Site `http://127.0.0.1:8000`, yönetim paneli `http://127.0.0.1:8000/yonetim/` adresinde açılır. Yönetici hesabı için `python manage.py createsuperuser` çalıştır; panele e-postanla girersin.

## Testler

```bash
python manage.py test
```

## Nerede ne var

- `accounts/`: kayıt, giriş, kullanıcı modeli
- `polls/`: anketler; oylama kuralları `voting.py` içinde
- `templates/`, `static/`: arayüz
- `CLAUDE.md`: ürün kuralları ve teknik kararlar
- `ASAMALAR.md`: geliştirme aşamaları ve yayınlama adımları
