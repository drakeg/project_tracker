import base64

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .models import InstallationBranding

PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8"
    "/x8AAwMCAO+jR1sAAAAASUVORK5CYII="
)


class BrandingAssetTests(TestCase):
    def setUp(self):
        self.branding = InstallationBranding.objects.create()
        user = get_user_model().objects.create_superuser(
            username="asset-admin", password="test-password-123"
        )
        self.client.force_login(user)
        self.url = "/admin/projects/installationbranding/1/change/"

    def save_branding(self, **fields):
        return self.client.post(
            self.url,
            {
                "product_name": "Acme",
                "company_name": "",
                "accent_color": "#2457A7",
                **fields,
            },
        )

    def test_upload_and_render_assets(self):
        response = self.save_branding(
            logo_upload=SimpleUploadedFile("logo.png", PNG),
            favicon_upload=SimpleUploadedFile("icon.png", PNG),
        )
        self.assertEqual(response.status_code, 302)
        self.client.logout()
        for asset in ("logo", "favicon"):
            response = self.client.get(f"/branding/{asset}/")
            self.assertEqual(response.content, PNG)
            self.assertEqual(response["Content-Type"], "image/png")
            self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        for path in ("/projects/", "/api/docs/"):
            self.assertContains(self.client.get(path), "/branding/logo/")
            self.assertContains(self.client.get(path), "/branding/favicon/")

    def test_reject_non_png(self):
        response = self.save_branding(
            logo_upload=SimpleUploadedFile("logo.png", b"<svg></svg>")
        )
        self.assertContains(response, "Upload a PNG within the stated size limit.")
        self.branding.refresh_from_db()
        self.assertFalse(self.branding.logo_png)

    def test_reject_oversized_upload(self):
        response = self.save_branding(
            favicon_upload=SimpleUploadedFile("icon.png", PNG + b"x" * 65536)
        )
        self.assertContains(response, "Upload a PNG within the stated size limit.")

    def test_clear_logo_preserves_favicon(self):
        self.branding.logo_png = PNG
        self.branding.favicon_png = PNG
        self.branding.save()
        response = self.save_branding(clear_logo="on")
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get("/branding/logo/").status_code, 404)
        self.assertEqual(self.client.get("/branding/favicon/").content, PNG)

    def test_missing_and_unknown_assets(self):
        for asset in ("logo", "favicon", "secret"):
            self.assertEqual(self.client.get(f"/branding/{asset}/").status_code, 404)

    def test_anonymous_cannot_upload(self):
        self.client.logout()
        response = self.save_branding(logo_upload=SimpleUploadedFile("logo.png", PNG))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)
        self.branding.refresh_from_db()
        self.assertFalse(self.branding.logo_png)

    def test_saved_preview(self):
        self.branding.product_name = "Acme Preview"
        self.branding.logo_png = PNG
        self.branding.save()
        response = self.client.get(self.url)
        self.assertContains(response, "Saved branding preview")
        self.assertContains(response, "/branding/logo/")
        self.assertContains(response, "Acme Preview")

    def test_reset_restores_defaults(self):
        self.branding.logo_png = PNG
        self.branding.favicon_png = PNG
        self.branding.save()
        response = self.save_branding(reset_branding="on")
        self.assertEqual(response.status_code, 302)
        self.branding.refresh_from_db()
        self.assertEqual(self.branding.product_name, "Project Tracker")
        self.assertEqual(self.branding.company_name, "")
        self.assertEqual(self.branding.accent_color, "#2457A7")
        self.assertFalse(self.branding.logo_png)
        self.assertFalse(self.branding.favicon_png)

    def test_reset_rejects_conflicting_upload(self):
        response = self.save_branding(
            reset_branding="on",
            logo_upload=SimpleUploadedFile("logo.png", PNG),
        )
        self.assertContains(response, "Reset cannot be combined with uploads.")
        self.branding.refresh_from_db()
        self.assertFalse(self.branding.logo_png)
