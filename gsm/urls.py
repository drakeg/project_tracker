"""URL configuration for the project tracker application."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from django.views.generic import TemplateView
from rest_framework.permissions import AllowAny
from rest_framework.schemas import get_schema_view
from rest_framework.schemas.openapi import SchemaGenerator

from projects.branding import branding_asset
from projects.health import health
from projects.models import InstallationBranding


class BrandedSchemaGenerator(SchemaGenerator):
    def get_schema(self, request=None, public=False):
        schema = super().get_schema(request=request, public=public)
        if schema is not None:
            name = (
                InstallationBranding.objects.filter(pk=1)
                .values_list("product_name", flat=True)
                .first()
            )
            schema["info"]["title"] = f"{name or 'Project Tracker'} API"
        return schema


class BrandedPasswordResetView(auth_views.PasswordResetView):
    def form_valid(self, form):
        name = (
            InstallationBranding.objects.filter(pk=1)
            .values_list("product_name", flat=True)
            .first()
        )
        self.extra_email_context = {"product_name": name or "Project Tracker"}
        return super().form_valid(form)


schema_view = get_schema_view(
    generator_class=BrandedSchemaGenerator,
    title="Project Tracker API",
    description="OpenAPI schema for the project tracker REST API.",
    version="1.0.0",
    permission_classes=[AllowAny],
    patterns=[
        path("api/projects/", include("projects.api_urls")),
    ],
)

urlpatterns = [
    path("health/", health, name="health"),
    path("branding/<str:asset>/", branding_asset, name="branding-asset"),
    path("api/projects/", include("projects.api_urls")),
    path("api-auth/", include("rest_framework.urls")),
    path(
        "account/password-reset/",
        BrandedPasswordResetView.as_view(
            template_name="registration/password_reset_form.html",
            email_template_name="registration/password_reset_email.html",
            subject_template_name="registration/password_reset_subject.txt",
        ),
        name="password_reset",
    ),
    path(
        "account/password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(),
        name="password_reset_done",
    ),
    path(
        "account/reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path(
        "account/reset/done/",
        auth_views.PasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
    path("api/schema/", schema_view, name="openapi-schema"),
    path(
        "api/docs/",
        TemplateView.as_view(
            template_name="swagger-ui.html",
            extra_context={"schema_url": "openapi-schema"},
        ),
        name="swagger-ui",
    ),
    path("projects/", include("projects.urls")),
    path("admin/", admin.site.urls),
]
