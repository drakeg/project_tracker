from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from .models import InstallationBranding


class InstallationBrandingTests(TestCase):
    def test_default_branding(self):
        response = self.client.get("/projects/")
        self.assertContains(response, "<title>Project Tracker</title>")
        self.assertFalse(InstallationBranding.objects.exists())

    def test_custom_branding_in_customer_pages(self):
        InstallationBranding.objects.create(
            product_name="Acme Projects", company_name="Acme Company"
        )
        response = self.client.get("/projects/")
        self.assertContains(response, "<title>Acme Projects</title>")
        self.assertContains(response, "Acme Company")
        response = self.client.get("/api/docs/")
        self.assertContains(response, "Acme Projects API Documentation")

    def test_branding_escapes_html(self):
        InstallationBranding.objects.create(product_name="<script>alert(1)</script>")
        response = self.client.get("/projects/")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_only_one_configuration_is_allowed(self):
        InstallationBranding.objects.create()
        with self.assertRaises(IntegrityError), transaction.atomic():
            InstallationBranding.objects.create(pk=2)

    def test_superuser_can_edit_branding(self):
        user = get_user_model().objects.create_superuser(
            username="branding-admin", password="test-password-123"
        )
        self.client.force_login(user)
        InstallationBranding.objects.create()
        response = self.client.post(
            "/admin/projects/installationbranding/1/change/",
            {
                "product_name": "New Brand",
                "company_name": "New Company",
                "accent_color": "#123456",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            InstallationBranding.objects.get(pk=1).product_name, "New Brand"
        )

    def test_non_staff_cannot_edit_branding(self):
        user = get_user_model().objects.create_user(
            username="regular-user", password="test-password-123"
        )
        self.client.force_login(user)
        InstallationBranding.objects.create()
        response = self.client.get("/admin/projects/installationbranding/1/change/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_custom_accent_on_customer_pages(self):
        InstallationBranding.objects.create(accent_color="#123456")
        for path in ("/projects/", "/api/docs/"):
            with self.subTest(path=path):
                self.assertContains(self.client.get(path), "4px solid #123456")

    def test_invalid_stored_accent_uses_safe_default(self):
        InstallationBranding.objects.create(accent_color="invalid")
        self.assertContains(self.client.get("/projects/"), "4px solid #2457A7")

    def test_admin_rejects_invalid_accent(self):
        user = get_user_model().objects.create_superuser(
            username="color-admin", password="test-password-123"
        )
        self.client.force_login(user)
        InstallationBranding.objects.create()
        response = self.client.post(
            "/admin/projects/installationbranding/1/change/",
            {
                "product_name": "Project Tracker",
                "company_name": "",
                "accent_color": "red",
            },
        )
        self.assertContains(response, "Use #RRGGBB.")
        self.assertEqual(InstallationBranding.objects.get(pk=1).accent_color, "#2457A7")

    def test_branded_login_pages(self):
        InstallationBranding.objects.create(product_name="Acme Workspace")
        for path in ("/admin/login/", "/api-auth/login/"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertContains(response, "Acme Workspace")
                self.assertContains(response, 'name="csrfmiddlewaretoken"')
                self.assertContains(response, 'name="password"')

    def test_branded_admin_index(self):
        InstallationBranding.objects.create(product_name="Acme Workspace")
        user = get_user_model().objects.create_superuser(
            username="site-admin", password="test-password-123"
        )
        self.client.force_login(user)
        self.assertContains(self.client.get("/admin/"), "Acme Workspace")

    def test_schema_uses_default_product_name(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["info"]["title"], "Project Tracker API")

    def test_schema_reflects_updated_product_name(self):
        branding = InstallationBranding.objects.create(product_name="Acme")
        for name in ("Acme", "New Acme"):
            branding.product_name = name
            branding.save()
            response = self.client.get("/api/schema/")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data["info"]["title"], f"{name} API")
