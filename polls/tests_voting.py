import uuid

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import Poll, Vote
from .tests import create_poll, create_user
from .voting import VISITOR_COOKIE, percentage


def add_votes(option, count):
    Vote.objects.bulk_create(Vote(poll=option.poll, option=option, visitor_id=uuid.uuid4()) for _ in range(count))


class VoteTests(TestCase):
    def setUp(self):
        self.owner = create_user("deniz")
        self.voter = create_user("secmen")
        self.poll = create_poll(self.owner)
        self.first, self.second = self.poll.options.all()
        self.url = reverse("polls:vote", args=[self.poll.pk])

    def vote(self, option, client=None, fetch=False, **data):
        headers = {"X-Requested-With": "fetch"} if fetch else {}
        return (client or self.client).post(self.url, {"option": option.pk} | data, headers=headers)

    def test_visitor_can_vote_and_gets_a_signed_cookie(self):
        self.assertNotIn(VISITOR_COOKIE, self.client.get(self.poll.get_absolute_url()).cookies)
        response = self.vote(self.first)
        self.assertRedirects(response, f"{self.poll.get_absolute_url()}#anket-{self.poll.pk}")
        vote = Vote.objects.get()
        self.assertEqual((vote.option, vote.user), (self.first, None))
        cookie = response.cookies[VISITOR_COOKIE]
        self.assertTrue(cookie.value.startswith(f"{vote.visitor_id}:"))
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")
        self.assertEqual(cookie["max-age"], 60 * 60 * 24 * 365)

    def test_second_vote_is_rejected_and_first_one_stays(self):
        self.vote(self.first)
        response = self.client.post(self.url, {"option": self.second.pk}, follow=True)
        self.assertContains(response, "Bu ankete zaten oy verdin.")
        self.assertEqual(Vote.objects.get().option, self.first)

    def test_visitor_cannot_vote_again_after_logging_in(self):
        self.vote(self.first)
        self.client.force_login(self.voter)
        self.assertNotContains(self.client.get(self.poll.get_absolute_url()), "data-vote-form")
        self.vote(self.second)
        self.assertEqual(Vote.objects.get().option, self.first)

    def test_member_cannot_vote_again_from_another_device(self):
        self.client.force_login(self.voter)
        self.vote(self.first)
        self.assertEqual(Vote.objects.get().user, self.voter)
        other_device = self.client_class()
        other_device.force_login(self.voter)
        self.assertContains(self.vote(self.second, client=other_device, fetch=True), "Bu ankete zaten oy verdin.")
        self.assertEqual(Vote.objects.get().option, self.first)

    def test_member_cannot_vote_again_after_logout(self):
        self.client.force_login(self.voter)
        self.vote(self.first)
        self.client.post(reverse("accounts:logout"))
        self.vote(self.second)
        self.assertEqual(Vote.objects.get().option, self.first)

    def test_tampered_cookie_is_ignored(self):
        self.client.cookies[VISITOR_COOKIE] = f"{uuid.uuid4()}:sahte:imza"
        self.assertEqual(self.client.get(self.poll.get_absolute_url()).status_code, 200)
        self.assertIn(VISITOR_COOKIE, self.vote(self.first).cookies)

    def test_invalid_options_are_rejected(self):
        foreign = create_poll(self.owner, question="Başka anket").options.first()
        self.assertEqual(self.vote(foreign, fetch=True).status_code, 400)
        for value in ["", "abc", "9" * 30]:
            response = self.client.post(self.url, {"option": value}, follow=True)
            self.assertContains(response, "Bu seçenek bulunamadı, tekrar dene.")
        self.assertFalse(Vote.objects.exists())

    def test_hidden_poll_and_get_request_are_rejected(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)
        Poll.objects.update(is_hidden=True)
        self.assertEqual(self.vote(self.first).status_code, 404)
        self.assertFalse(Vote.objects.exists())

    def test_csrf_token_is_required(self):
        strict = self.client_class(enforce_csrf_checks=True)
        self.assertEqual(self.vote(self.first, client=strict).status_code, 403)

    def test_returns_to_the_page_the_vote_came_from(self):
        self.assertEqual(self.vote(self.first, next="/?sayfa=2").url, f"/?sayfa=2#anket-{self.poll.pk}")
        response = self.vote(self.first, next="https://kotu.example/")
        self.assertTrue(response.url.startswith(self.poll.get_absolute_url()))

    def test_fetch_vote_returns_only_the_updated_part(self):
        add_votes(self.second, 2)
        response = self.vote(self.first, fetch=True)
        self.assertTemplateUsed(response, "polls/_poll_body.html")
        self.assertNotContains(response, "<html")
        self.assertNotContains(response, "data-vote-form")
        self.assertContains(response, "Senin oyun", count=1)
        self.assertContains(response, "%33")
        self.assertContains(response, "%67")
        self.assertIn(VISITOR_COOKIE, response.cookies)


class ResultPrivacyTests(TestCase):
    def setUp(self):
        self.owner = create_user("deniz")
        self.poll = create_poll(self.owner)
        self.first, self.second = self.poll.options.all()
        add_votes(self.first, 17)
        add_votes(self.second, 6)
        self.pages = [reverse("polls:list"), self.poll.get_absolute_url()]

    def test_option_counts_are_not_in_html_before_voting(self):
        for user in [None, create_user("secmen")]:
            if user:
                self.client.force_login(user)
            for url in self.pages:
                response = self.client.get(url)
                self.assertContains(response, "23 oy")
                for secret in ["17 oy", "6 oy", "%74", "%26", "option__result"]:
                    self.assertNotContains(response, secret)

    def test_results_are_shown_after_voting(self):
        self.client.post(reverse("polls:vote", args=[self.poll.pk]), {"option": self.first.pk})
        for url in self.pages:
            response = self.client.get(url)
            for text in ["24 oy", "18 oy", "6 oy", "%75", "%25", "Senin oyun"]:
                self.assertContains(response, text)

    def test_owner_sees_results_and_can_still_vote(self):
        self.client.force_login(self.owner)
        for url in [*self.pages, reverse("polls:mine")]:
            response = self.client.get(url)
            self.assertContains(response, "17 oy")
            self.assertContains(response, "data-vote-form")
            self.assertNotContains(response, "Senin oyun")

    def test_percentage_rounding(self):
        cases = {(0, 0): 0, (0, 5): 0, (1, 3): 33, (2, 3): 67, (1, 8): 13, (5, 5): 100}
        for (count, total), expected in cases.items():
            self.assertEqual(percentage(count, total), expected)


class QueryCountTests(TestCase):
    def test_list_query_count_does_not_grow_with_polls(self):
        user = create_user("deniz")
        self.client.force_login(user)

        def add_voted_polls(count):
            for _ in range(count):
                poll = create_poll(user)
                self.client.post(reverse("polls:vote", args=[poll.pk]), {"option": poll.options.first().pk})

        def count_queries():
            with CaptureQueriesContext(connection) as queries:
                self.client.get(reverse("polls:list"))
            return len(queries)

        add_voted_polls(2)
        before = count_queries()
        add_voted_polls(8)
        self.assertEqual(count_queries(), before)
