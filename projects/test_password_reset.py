import re

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase, override_settings

from .models import InstallationBranding


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class PasswordResetTests(TestCase):
    def setUp(self):
        InstallationBranding.objects.create(product_name="Acme Workspace")
        self.user = get_user_model().objects.create_user(
            username="reset-user",
            email="user@example.com",
            password="old-password-123",
        )

    def test_branded_reset_workflow(self):
        response = self.client.get("/account/password-reset/")
        self.assertContains(response, "Acme Workspace")
        response = self.client.post(
            "/account/password-reset/", {"email": self.user.email}
        )
        self.assertRedirects(response, "/account/password-reset/done/")
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].subject, "Acme Workspace password reset")
        self.assertIn("Acme Workspace", mail.outbox[0].body)
        match = re.search(r"/account/reset/[^\s]+", mail.outbox[0].body)
        self.assertIsNotNone(match)
        response = self.client.get(match.group(), follow=True)
        self.assertContains(response, "Choose a new password")
        path = response.redirect_chain[-1][0]
        response = self.client.post(
            path,
            {
                "new_password1": "New-secure-pass-843!",
                "new_password2": "New-secure-pass-843!",
            },
        )
        self.assertRedirects(response, "/account/reset/done/")
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-secure-pass-843!"))

    def test_unknown_email_has_same_confirmation(self):
        response = self.client.post(
            "/account/password-reset/", {"email": "unknown@example.com"}
        )
        self.assertRedirects(response, "/account/password-reset/done/")
        self.assertEqual(len(mail.outbox), 0)
