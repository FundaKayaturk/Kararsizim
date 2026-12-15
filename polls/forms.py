from django import forms
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Option, Poll

MIN_OPTIONS = 2
MAX_OPTIONS = 5


def is_duplicate(text, others):
    """Büyük/küçük harf farkını yok sayar. Türkçe I/ı ve İ/i eşleşmesini de tanır."""

    def turkish_lower(value):
        return value.replace("İ", "i").replace("I", "ı").lower()

    return any(
        text.casefold() == other.casefold() or turkish_lower(text) == turkish_lower(other)
        for other in others
    )


class OptionListInput(forms.Widget):
    """Aynı adı taşıyan birden çok kutuyu liste olarak okur. HTML'i create.html çizer."""

    def value_from_datadict(self, data, files, name):
        return data.getlist(name)


class OptionListField(forms.Field):
    widget = OptionListInput

    def clean(self, value):
        text_field = forms.CharField(
            required=False,
            max_length=80,
            error_messages={"max_length": "Bir seçenek en fazla 80 karakter olabilir."},
        )
        options = [text for text in map(text_field.clean, value) if text]
        if len(options) < MIN_OPTIONS:
            raise ValidationError(f"En az {MIN_OPTIONS} seçenek yazmalısın.")
        if len(options) > MAX_OPTIONS:
            raise ValidationError(f"En fazla {MAX_OPTIONS} seçenek ekleyebilirsin.")
        if any(is_duplicate(text, options[:index]) for index, text in enumerate(options)):
            raise ValidationError("Aynı seçeneği iki kez yazmışsın.")
        return options


class MultilineField(forms.CharField):
    """Tarayıcı satır sonunu \\r\\n gönderir; karakter sınırı sayfadakiyle aynı olsun diye \\n yapılır."""

    widget = forms.Textarea(attrs={"rows": 3})

    def to_python(self, value):
        return super().to_python(value).replace("\r\n", "\n")


class PollForm(forms.ModelForm):
    question = forms.CharField(
        label="Soru",
        min_length=5,
        max_length=160,
        widget=forms.TextInput(attrs={"placeholder": "Bugün sinemaya mı gitsem, restorana mı?"}),
        error_messages={
            "required": "Bir soru yazmalısın.",
            "min_length": "Soru en az 5 karakter olmalı.",
            "max_length": "Soru en fazla 160 karakter olabilir.",
        },
    )
    description = MultilineField(
        label="Açıklama (isteğe bağlı)",
        required=False,
        max_length=300,
        help_text="Karar vermelerine yardım edecek bir ayrıntı ekleyebilirsin.",
        error_messages={"max_length": "Açıklama en fazla 300 karakter olabilir."},
    )
    options = OptionListField()

    class Meta:
        model = Poll
        fields = ["question", "description"]

    @property
    def option_rows(self):
        """Formdaki 5 satır. İlk ikisi ve dolu olanlar görünür, kalanını poll-form.js açar."""
        values = (self["options"].value() or [])[:MAX_OPTIONS]
        values += [""] * (MAX_OPTIONS - len(values))
        last_filled = max((i for i, value in enumerate(values, 1) if value.strip()), default=0)
        visible = max(MIN_OPTIONS, last_filled)
        return [
            {"position": position, "value": value, "hidden": position > visible}
            for position, value in enumerate(values, 1)
        ]

    def save(self, author):
        with transaction.atomic():
            self.instance.author = author
            poll = super().save()
            Option.objects.bulk_create(
                Option(poll=poll, text=text, position=position)
                for position, text in enumerate(self.cleaned_data["options"], 1)
            )
        return poll
