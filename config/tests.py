from django.template.loader import render_to_string
from django.test import TestCase


class ErrorPageTests(TestCase):
    def test_not_found_page(self):
        response = self.client.get("/anket/999/")
        self.assertContains(response, "Bu sayfa yok.", status_code=404)

    def test_csrf_failure_page(self):
        strict = self.client_class(enforce_csrf_checks=True)
        self.assertContains(strict.post("/giris/"), "Sayfanın süresi doldu.", status_code=403)

    def test_server_error_page_needs_no_context(self):
        with self.assertNumQueries(0):
            self.assertIn("Bir şeyler ters gitti.", render_to_string("500.html"))
