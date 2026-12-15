"""Kim oy verdi, sonuçları kim görebilir: oylama kurallarının tamamı burada."""

import uuid

from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import Count, Q

from .models import Vote

VISITOR_COOKIE = "visitor_id"
VISITOR_COOKIE_AGE = 60 * 60 * 24 * 365


def get_visitor_id(request):
    """İmzalı çerezdeki kimliği döner. Çerez yoksa veya bozuksa None."""
    value = request.get_signed_cookie(VISITOR_COOKIE, default=None, max_age=VISITOR_COOKIE_AGE)
    try:
        return uuid.UUID(value)
    except (TypeError, ValueError):
        return None


def set_visitor_cookie(response, visitor_id):
    response.set_signed_cookie(
        VISITOR_COOKIE,
        str(visitor_id),
        max_age=VISITOR_COOKIE_AGE,
        httponly=True,
        samesite="Lax",
        secure=settings.SESSION_COOKIE_SECURE,
    )


def cast_vote(poll, option, user, visitor_id):
    """Oyu kaydeder. Bu ziyaretçi veya üye daha önce oy verdiyse False döner.

    Önceden kontrol etmek yerine veritabanı kısıtlarına güveniyoruz: aynı anda
    gelen iki istekten yalnızca biri kaydedilebilir.
    """
    try:
        with transaction.atomic():
            Vote.objects.create(
                poll=poll,
                option=option,
                user=user if user.is_authenticated else None,
                visitor_id=visitor_id,
            )
    except IntegrityError:
        return False
    return True


def percentage(count, total):
    """Tam sayıya yuvarlar, yarımlar yukarı gider."""
    return (200 * count + total) // (2 * total) if total else 0


def prepare_polls(polls, user, visitor_id):
    """Anketlere, bu kişinin görebileceği oylama bilgisini ekler.

    Anket sayısı ne olursa olsun en fazla iki sorgu yapar. Seçenek sayıları yalnızca
    sonucu görebilen kişi için hesaplanır, böylece şablondan yanlışlıkla sızamaz.
    """
    polls = list(polls)
    my_votes = _find_my_votes(polls, user, visitor_id)

    for poll in polls:
        poll.my_option_id = my_votes.get(poll.pk)
        poll.can_vote = poll.my_option_id is None
        poll.show_results = not poll.can_vote or poll.author_id == user.pk

    open_polls = [poll for poll in polls if poll.show_results]
    if open_polls:
        rows = Vote.objects.filter(poll__in=open_polls).values("option_id").annotate(count=Count("id"))
        counts = {row["option_id"]: row["count"] for row in rows}
        for poll in open_polls:
            options = poll.options.all()
            poll.vote_count = sum(counts.get(option.pk, 0) for option in options)
            for option in options:
                option.vote_count = counts.get(option.pk, 0)
                option.percent = percentage(option.vote_count, poll.vote_count)
                option.is_mine = option.pk == poll.my_option_id
    return polls


def _find_my_votes(polls, user, visitor_id):
    mine = Q()
    if visitor_id:
        mine |= Q(visitor_id=visitor_id)
    if user.is_authenticated:
        mine |= Q(user=user)
    if not mine or not polls:
        return {}

    votes = {}
    for poll_id, option_id, user_id in Vote.objects.filter(mine, poll__in=polls).values_list(
        "poll_id", "option_id", "user_id"
    ):
        # Ortak tarayıcıda iki eşleşme olabilir; üyenin kendi oyu önceliklidir.
        if poll_id not in votes or (user_id and user_id == user.pk):
            votes[poll_id] = option_id
    return votes
