from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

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
