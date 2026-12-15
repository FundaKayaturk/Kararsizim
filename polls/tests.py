from django.conf import settings
from django.test import TestCase
from django.urls import reverse


class PollListTests(TestCase):
    def test_home_page_shows_title_and_empty_message(self):
        response = self.client.get(reverse("polls:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, settings.SITE_NAME)
        self.assertContains(response, "Henüz anket yok. İlk soruyu sen sor.")
