import random
import uuid
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from polls.models import Option, Poll, Vote

USERNAMES = ["zeynep_demo", "mert_demo", "elif_demo"]

POLLS = [
    ("Bugün sinemaya mı gitsem, restorana mı?", "", ["Sinema", "Restoran"]),
    (
        "Saçımı kısacık kestirsem pişman olur muyum?",
        "Beş yıldır uzun kullanıyorum, dalgalı ve gür.",
        ["Kestir gitsin", "Omuz hizası yeter", "Sakın dokunma"],
    ),
    ("Hafta sonu için nereye kaçsam?", "İstanbul'dan arabayla, iki gün.", ["Ağva", "Bozcaada", "Abant", "Edirne", "Evde kal"]),
    ("Kediye hangi isim yakışır?", "Turuncu, çok yaramaz.", ["Mandalina", "Paşa", "Zencefil", "Tarçın"]),
    ("İlk telefonum için iOS mu, Android mi?", "", ["iOS", "Android"]),
    ("Akşama ne pişirsem?", "Dolapta kıyma, patlıcan ve yoğurt var.", ["Karnıyarık", "Ali nazik", "Makarna", "Dışarıdan söyle"]),
    ("Spor salonuna sabah mı gitsem, akşam mı?", "", ["Sabah", "Akşam"]),
    ("Mezuniyete ne giysem?", "Haziranda, açık havada.", ["Takım elbise", "Keten gömlek", "Elbise"]),
    ("Yeni dil öğrenmeye hangisiyle başlasam?", "İngilizcem iyi.", ["İspanyolca", "Almanca", "Japonca", "Korece", "İtalyanca"]),
    ("Odamın duvarı hangi renk olsun?", "", ["Adaçayı yeşili", "Kırık beyaz", "Toz mavi"]),
    ("Eski sevgilim mesaj attı, cevap yazsam mı?", "Altı ay olmuştu.", ["Yaz", "Yazma", "Bir hafta bekle"]),
    ("Pazar kahvaltısı evde mi, dışarıda mı?", "", ["Evde", "Dışarıda"]),
    ("Doğum günü hediyesi ne alsam?", "Bütçem 1000 lira, kardeşim 17 yaşında.", ["Kulaklık", "Kitap seti", "Konser bileti", "Para ver geç"]),
    ("Tatilde deniz mi, dağ mı?", "", ["Deniz", "Dağ"]),
    ("Bu gece hangi türde film izlesek?", "Dört kişiyiz, kimse anlaşamıyor.", ["Komedi", "Korku", "Bilim kurgu", "Animasyon"]),
]


class Command(BaseCommand):
    help = "Yerelde denemek için 3 kullanıcı, 15 anket ve örnek oylar ekler. Tekrar çalıştırmak kopya oluşturmaz."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo yalnızca DEBUG=True iken çalışır.")

        User = get_user_model()
        users = []
        for username in USERNAMES:
            user, created = User.objects.get_or_create(
                email=f"{username}@example.com", defaults={"username": username}
            )
            if created:
                user.set_unusable_password()
                user.save()
            users.append(user)

        added = added_votes = 0
        for index, (question, description, texts) in enumerate(POLLS):
            poll, created = Poll.objects.get_or_create(
                author=users[index % len(users)], question=question, defaults={"description": description}
            )
            if created:
                added += 1
                Option.objects.bulk_create(
                    Option(poll=poll, text=text, position=position) for position, text in enumerate(texts, 1)
                )
                created_at = timezone.now() - timedelta(minutes=7 + 190 * index)
                Poll.objects.filter(pk=poll.pk).update(created_at=created_at)
            if not poll.votes.exists():
                added_votes += self.add_votes(poll, rng=random.Random(index))

        self.stdout.write(self.style.SUCCESS(f"{added} örnek anket ve {added_votes} oy eklendi."))

    def add_votes(self, poll, rng):
        options = list(poll.options.all())
        weights = [rng.randint(1, 10) for _ in options]
        chosen = rng.choices(options, weights=weights, k=rng.randint(5, 60))
        Vote.objects.bulk_create(Vote(poll=poll, option=option, visitor_id=uuid.uuid4()) for option in chosen)
        return len(chosen)
