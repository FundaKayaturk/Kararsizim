from django.conf import settings
from django.db import models
from django.db.models import Count
from django.urls import reverse


class PollQuerySet(models.QuerySet):
    def visible(self):
        return self.filter(is_hidden=False)

    def for_display(self):
        """Kart ve detay sayfalarının ihtiyaç duyduğu her şeyi sabit sayıda sorguyla getirir."""
        return (
            self.visible()
            .select_related("author")
            .prefetch_related("options")
            .annotate(vote_count=Count("votes"))
            .order_by("-created_at", "-id")  # annotate, Meta.ordering'i devre dışı bırakır
        )


class Poll(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="polls", verbose_name="yazar"
    )
    question = models.CharField("soru", max_length=160)
    description = models.CharField("açıklama", max_length=300, blank=True)
    is_hidden = models.BooleanField("gizli", default=False)
    created_at = models.DateTimeField("oluşturulma", auto_now_add=True, db_index=True)

    objects = PollQuerySet.as_manager()

    class Meta:
        verbose_name = "anket"
        verbose_name_plural = "anketler"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.question

    def get_absolute_url(self):
        return reverse("polls:detail", args=[self.pk])


class Option(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="options", verbose_name="anket")
    text = models.CharField("seçenek", max_length=80)
    position = models.PositiveSmallIntegerField("sıra")  # 1-5, seçeneğin rengini de belirler

    class Meta:
        verbose_name = "seçenek"
        verbose_name_plural = "seçenekler"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["poll", "position"], name="option_poll_position_unique"),
            models.CheckConstraint(condition=models.Q(position__range=(1, 5)), name="option_position_1_5"),
        ]

    def __str__(self):
        return self.text


class Vote(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="votes", verbose_name="anket")
    option = models.ForeignKey(Option, on_delete=models.CASCADE, related_name="votes", verbose_name="seçenek")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="votes",
        verbose_name="üye",
    )
    visitor_id = models.UUIDField("ziyaretçi")
    created_at = models.DateTimeField("tarih", auto_now_add=True)

    class Meta:
        verbose_name = "oy"
        verbose_name_plural = "oylar"
        constraints = [
            models.UniqueConstraint(fields=["poll", "visitor_id"], name="vote_poll_visitor_unique"),
            models.UniqueConstraint(fields=["poll", "user"], name="vote_poll_user_unique"),
        ]

    def __str__(self):
        return f"{self.poll} / {self.option}"
