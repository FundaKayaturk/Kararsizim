from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse, reverse_lazy

User = get_user_model()


class UserModelTests(TestCase):
    def test_email_is_stored_lowercase(self):
        user = User.objects.create_user(username="deniz", email="Deniz@Ornek.COM", password="gizli-parola-1")
        self.assertEqual(user.email, "deniz@ornek.com")

    def test_username_is_unique_regardless_of_case(self):
        User.objects.create_user(username="Ali", email="a@ornek.com", password="gizli-parola-1")
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create_user(username="ali", email="b@ornek.com", password="gizli-parola-1")


class AdminTests(TestCase):
    def setUp(self):
        User.objects.create_superuser(username="yonetici", email="yonetici@ornek.com", password="gizli-parola-1")

    def test_admin_can_log_in_with_email_and_add_user(self):
        login = self.client.post(
            reverse("admin:login"),
            {"username": "yonetici@ornek.com", "password": "gizli-parola-1"},
        )
        self.assertEqual(login.status_code, 302)
        response = self.client.post(
            reverse("admin:accounts_user_add"),
            {
                "email": "Yeni@Ornek.com",
                "username": "yeni_uye",
                "usable_password": "true",
                "password1": "baska-parola-42",
                "password2": "baska-parola-42",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(email="yeni@ornek.com").exists())
        self.assertEqual(self.client.get(reverse("admin:accounts_user_changelist")).status_code, 200)


class SignupTests(TestCase):
    url = reverse_lazy("accounts:signup")

    def data(self, **changes):
        return {
            "email": "Deniz@Ornek.com",
            "username": "deniz_1",
            "password1": "mavi-kapi-42",
            "password2": "mavi-kapi-42",
        } | changes

    def test_valid_signup_creates_user_and_logs_in(self):
        response = self.client.post(self.url, self.data(), follow=True)
        self.assertRedirects(response, reverse("polls:list"))
        user = User.objects.get()
        self.assertEqual(user.email, "deniz@ornek.com")
        self.assertEqual(response.context["user"], user)
        self.assertContains(response, "deniz_1")
        self.assertNotContains(response, "ornek.com")

    def test_duplicate_email_and_username_are_rejected_regardless_of_case(self):
        User.objects.create_user(username="Ali", email="ali@ornek.com", password="mavi-kapi-42")
        response = self.client.post(self.url, self.data(email="ALI@ornek.com", username="ali"))
        self.assertFormError(response.context["form"], "email", "Bu e-postayla açılmış bir hesap var.")
        self.assertFormError(response.context["form"], "username", "Bu kullanıcı adı alınmış.")
        self.assertEqual(User.objects.count(), 1)

    def test_invalid_usernames_are_rejected(self):
        for username in ["ab", "a" * 21, "deniz yıldızı", "çiçek", "a.b.c", ""]:
            with self.subTest(username=username):
                response = self.client.post(self.url, self.data(username=username))
                self.assertTrue(response.context["form"].errors["username"])
        self.assertFalse(User.objects.exists())

    def test_password_errors_are_shown_on_their_own_fields(self):
        response = self.client.post(self.url, self.data(password1="kisa-1", password2="kisa-1"))
        self.assertFormError(response.context["form"], "password1", "Parolan en az 8 karakter olmalı.")
        response = self.client.post(self.url, self.data(password2="baska-parola"))
        self.assertFormError(response.context["form"], "password2", "Parolalar aynı değil.")
        self.assertFalse(User.objects.exists())


class LoginLogoutTests(TestCase):
    url = reverse_lazy("accounts:login")

    def setUp(self):
        self.user = User.objects.create_user(username="deniz", email="deniz@ornek.com", password="mavi-kapi-42")

    def test_login_ignores_email_case(self):
        response = self.client.post(self.url, {"username": "DENIZ@Ornek.com", "password": "mavi-kapi-42"})
        self.assertRedirects(response, reverse("polls:list"))

    def test_wrong_password_shows_error(self):
        response = self.client.post(self.url, {"username": "deniz@ornek.com", "password": "yanlis"})
        self.assertContains(response, "E-posta veya parola hatalı.")

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"), follow=True)
        self.assertFalse(response.context["user"].is_authenticated)

    def test_logged_in_user_is_redirected_from_login_and_signup(self):
        self.client.force_login(self.user)
        for name in ["accounts:login", "accounts:signup"]:
            self.assertRedirects(self.client.get(reverse(name)), reverse("polls:list"))


class NextParameterTests(TestCase):
    signup_data = {
        "email": "deniz@ornek.com",
        "username": "deniz",
        "password1": "mavi-kapi-42",
        "password2": "mavi-kapi-42",
    }

    def test_safe_next_is_kept_between_pages(self):
        response = self.client.get(reverse("accounts:login"), {"next": "/anket/yeni/"})
        self.assertContains(response, '/kayit/?next=/anket/yeni/"')
        response = self.client.get(reverse("accounts:signup"), {"next": "/anket/yeni/"})
        self.assertContains(response, '/giris/?next=/anket/yeni/"')

    def test_signup_redirects_to_safe_next(self):
        response = self.client.post(reverse("accounts:signup"), self.signup_data | {"next": "/anket/yeni/"})
        self.assertRedirects(response, "/anket/yeni/", fetch_redirect_response=False)

    def test_external_next_is_ignored(self):
        for target in ["https://kotu.example/", "//kotu.example/"]:
            response = self.client.get(reverse("accounts:signup"), {"next": target})
            self.assertNotContains(response, "kotu.example")
        response = self.client.post(reverse("accounts:signup"), self.signup_data | {"next": "https://kotu.example/"})
        self.assertRedirects(response, reverse("polls:list"))
        self.client.post(reverse("accounts:logout"))
        response = self.client.post(
            reverse("accounts:login"),
            {"username": "deniz@ornek.com", "password": "mavi-kapi-42", "next": "https://kotu.example/"},
        )
        self.assertRedirects(response, reverse("polls:list"))
