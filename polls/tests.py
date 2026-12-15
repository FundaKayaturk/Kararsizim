from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Option, Poll
from .templatetags.poll_tags import time_ago


def create_user(username):
    return get_user_model().objects.create_user(
        username=username, email=f"{username}@gizli.example", password="mavi-kapi-42"
    )


def create_poll(author, question="Sinema mı, restoran mı?", options=("Sinema", "Restoran"), **fields):
    poll = Poll.objects.create(author=author, question=question, **fields)
    Option.objects.bulk_create(
        Option(poll=poll, text=text, position=position) for position, text in enumerate(options, 1)
    )
    return poll


class PollListTests(TestCase):
    def test_empty_list_shows_message(self):
        self.assertContains(self.client.get(reverse("polls:list")), "Henüz anket yok. İlk soruyu sen sor.")

    def test_polls_are_newest_first_and_paginated(self):
        author = create_user("deniz")
        polls = [create_poll(author, question=f"Soru numara {i}") for i in range(13)]
        first = self.client.get(reverse("polls:list"))
        self.assertEqual(list(first.context["page"]), polls[:0:-1])
        second = self.client.get(reverse("polls:list"), {"sayfa": 2})
        self.assertEqual(list(second.context["page"]), polls[:1])
        self.assertEqual(self.client.get(reverse("polls:list"), {"sayfa": "abc"}).status_code, 200)


class PollCreateTests(TestCase):
    url = "/anket/yeni/"

    def setUp(self):
        self.user = create_user("deniz")
        self.client.force_login(self.user)

    def post(self, options, **changes):
        data = {"question": "Akşama ne yesem?", "description": "", "options": options} | changes
        return self.client.post(self.url, data)

    def assertOptionError(self, options, message):
        response = self.post(options)
        self.assertFormError(response.context["form"], "options", message)
        self.assertFalse(Poll.objects.exists())

    def test_visitor_is_sent_to_login_with_explanation(self):
        self.client.logout()
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, "/giris/?next=/anket/yeni/")
        self.assertContains(response, "Anket oluşturmak için giriş yapman gerekiyor.")
        self.post(["Pizza", "Döner"])
        self.assertFalse(Poll.objects.exists())

    def test_two_and_five_options_are_accepted(self):
        for options in [["Pizza", "Döner"], ["a", "b", "c", "d", "e"]]:
            with self.subTest(options=options):
                response = self.post(options)
                poll = Poll.objects.first()
                self.assertRedirects(response, poll.get_absolute_url())
                self.assertEqual(poll.author, self.user)
                self.assertEqual(list(poll.options.values_list("position", "text")), list(enumerate(options, 1)))

    def test_text_is_trimmed_and_blank_options_are_ignored(self):
        self.post(["  Pizza ", "", "   ", "Döner"], question="  Akşama ne yesem?  ")
        poll = Poll.objects.get()
        self.assertEqual(poll.question, "Akşama ne yesem?")
        self.assertEqual([(o.position, o.text) for o in poll.options.all()], [(1, "Pizza"), (2, "Döner")])

    def test_invalid_option_lists_are_rejected(self):
        self.assertOptionError([], "En az 2 seçenek yazmalısın.")
        self.assertOptionError(["Pizza", " "], "En az 2 seçenek yazmalısın.")
        self.assertOptionError(list("abcdef"), "En fazla 5 seçenek ekleyebilirsin.")
        self.assertOptionError(["a" * 81, "b"], "Bir seçenek en fazla 80 karakter olabilir.")

    def test_duplicate_options_are_rejected_regardless_of_case(self):
        for pair in [("Pizza", "pizza "), ("IŞIK", "ışık"), ("İzmir", "izmir"), ("ICE", "ice")]:
            with self.subTest(pair=pair):
                self.assertOptionError(pair, "Aynı seçeneği iki kez yazmışsın.")

    def test_similar_turkish_words_are_not_duplicates(self):
        self.post(["Kır", "Kir"])
        self.assertEqual(Poll.objects.count(), 1)

    def test_question_and_description_limits(self):
        for changes in [{"question": ""}, {"question": "Ne?"}, {"question": "a" * 161}, {"description": "a" * 301}]:
            with self.subTest(changes=changes):
                response = self.post(["a", "b"], **changes)
                self.assertTrue(response.context["form"].errors[next(iter(changes))])
        self.assertFalse(Poll.objects.exists())

    def test_line_breaks_count_as_one_character(self):
        self.post(["a", "b"], description="a" * 149 + "\r\n" + "b" * 150)
        self.assertEqual(len(Poll.objects.get().description), 300)

    def test_typed_values_survive_an_error(self):
        response = self.post(["Pizza", "pizza", "Lahmacun"], question="Akşama hangisi?")
        self.assertContains(response, 'value="Akşama hangisi?"')
        rows = response.context["form"].option_rows
        self.assertEqual([row["value"] for row in rows], ["Pizza", "pizza", "Lahmacun", "", ""])
        self.assertEqual([row["hidden"] for row in rows], [False, False, False, True, True])

    def test_html_in_poll_is_escaped(self):
        self.post(["<script>alert(1)</script>", "b"], question="<b>Kalın</b> soru")
        response = self.client.get(reverse("polls:list"))
        self.assertNotContains(response, "<script>alert")
        self.assertNotContains(response, "<b>Kalın")


class PollAccessTests(TestCase):
    def setUp(self):
        self.owner = create_user("deniz")
        self.other = create_user("baska")
        self.poll = create_poll(self.owner)
        self.delete_url = reverse("polls:delete", args=[self.poll.pk])

    def test_email_is_never_shown_on_public_pages(self):
        for user in [None, self.other, self.owner]:
            if user:
                self.client.force_login(user)
            for url in [reverse("polls:list"), self.poll.get_absolute_url()]:
                response = self.client.get(url)
                self.assertContains(response, "deniz")
                self.assertNotContains(response, "gizli.example")

    def test_owner_can_delete(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(self.poll.get_absolute_url()), "Anketi sil")
        self.assertEqual(self.client.get(self.delete_url).status_code, 405)
        self.assertRedirects(self.client.post(self.delete_url), reverse("polls:mine"))
        self.assertFalse(Poll.objects.exists())

    def test_others_cannot_delete(self):
        self.assertRedirects(self.client.post(self.delete_url), f"/giris/?next={self.poll.get_absolute_url()}")
        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(self.poll.get_absolute_url()), "Anketi sil")
        self.assertEqual(self.client.post(self.delete_url).status_code, 404)
        self.assertTrue(Poll.objects.exists())

    def test_hidden_poll_is_not_reachable(self):
        Poll.objects.update(is_hidden=True)
        self.client.force_login(self.owner)
        self.assertNotContains(self.client.get(reverse("polls:list")), self.poll.question)
        self.assertNotContains(self.client.get(reverse("polls:mine")), self.poll.question)
        self.assertEqual(self.client.get(self.poll.get_absolute_url()).status_code, 404)
        self.assertEqual(self.client.post(self.delete_url).status_code, 404)

    def test_my_polls_shows_only_own_polls(self):
        self.assertRedirects(self.client.get(reverse("polls:mine")), "/giris/?next=/anketlerim/")
        self.client.force_login(self.other)
        self.assertContains(self.client.get(reverse("polls:mine")), "Henüz bir şey sormadın.")
        self.client.force_login(self.owner)
        self.assertContains(self.client.get(reverse("polls:mine")), self.poll.question)


class AdminTests(TestCase):
    def test_admin_pages_open(self):
        admin = get_user_model().objects.create_superuser("yonetici", "y@gizli.example", "mavi-kapi-42")
        poll = create_poll(admin)
        self.client.force_login(admin)
        for url in [
            reverse("admin:polls_poll_changelist"),
            reverse("admin:polls_poll_change", args=[poll.pk]),
            reverse("admin:polls_vote_changelist"),
        ]:
            self.assertEqual(self.client.get(url).status_code, 200)


class TimeAgoTests(TestCase):
    def test_uses_a_single_unit(self):
        now = timezone.now()
        self.assertEqual(time_ago(now), "az önce")
        self.assertEqual(time_ago(now - timedelta(hours=3, minutes=20)).replace("\xa0", " "), "3 saat önce")


class SeedDemoTests(TestCase):
    def test_refuses_to_run_without_debug(self):
        with self.assertRaises(CommandError):
            call_command("seed_demo")
        self.assertFalse(Poll.objects.exists())

    @override_settings(DEBUG=True)
    def test_adds_polls_once(self):
        for _ in range(2):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(Poll.objects.count(), 15)
        self.assertFalse(Poll.objects.filter(votes=None).exists())
        self.assertEqual(get_user_model().objects.count(), 3)
