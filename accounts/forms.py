from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, BaseUserCreationForm
from django.core.exceptions import ValidationError

from .models import User

# Django'nun parola mesajları "siz" diye hitap ediyor, biz "sen" diyoruz.
PASSWORD_ERRORS = {
    "password_too_short": "Parolan en az 8 karakter olmalı.",
    "password_too_common": "Bu parola çok yaygın, daha zor bir tane seç.",
    "password_entirely_numeric": "Parolan yalnızca rakamdan oluşamaz.",
    "password_too_similar": "Parolan kullanıcı adına veya e-postana çok benziyor.",
}

EMAIL_ERRORS = {"invalid": "Geçerli bir e-posta adresi yaz."}


class SignupForm(BaseUserCreationForm):
    error_messages = {"password_mismatch": "Parolalar aynı değil."}

    class Meta(BaseUserCreationForm.Meta):
        model = User
        fields = ["email", "username"]
        widgets = {"email": forms.EmailInput(attrs={"autocomplete": "email"})}
        help_texts = {
            "email": "Kimseye göstermeyiz.",
            "username": "Anketlerinde bu ad görünür. 3-20 karakter; harf, rakam ve alt çizgi.",
        }
        error_messages = {"email": EMAIL_ERRORS}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].help_text = "En az 8 karakter, yalnızca rakam olamaz."
        self.fields["password2"].label = "Parola (tekrar)"
        self.fields["password2"].help_text = ""

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError("Bu e-postayla açılmış bir hesap var.")
        return email

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("Bu kullanıcı adı alınmış.")
        return username

    def validate_password_for_user(self, user, password_field_name="password1"):
        password = self.cleaned_data.get(password_field_name)
        if not password:
            return
        try:
            password_validation.validate_password(password, user)
        except ValidationError as errors:
            for error in errors.error_list:
                self.add_error(password_field_name, PASSWORD_ERRORS.get(error.code, error))


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        widget=forms.EmailInput(attrs={"autofocus": True, "autocomplete": "email"}),
        error_messages=EMAIL_ERRORS,
    )

    error_messages = {
        "invalid_login": "E-posta veya parola hatalı.",
        "inactive": "Bu hesap kapalı.",
    }

    def clean_username(self):
        return self.cleaned_data["username"].lower()
