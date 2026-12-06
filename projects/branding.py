import re

from django.http import Http404, HttpResponse
from django.views.decorators.http import require_safe

from .models import InstallationBranding


def branding_context(request):
    branding = InstallationBranding.objects.filter(pk=1).first()
    branding = branding or InstallationBranding()
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", branding.accent_color):
        branding.accent_color = "#2457A7"
    return {"branding": branding}


@require_safe
def branding_asset(request, asset):
    fields = {"logo": "logo_png", "favicon": "favicon_png"}
    if asset not in fields:
        raise Http404
    data = (
        InstallationBranding.objects.filter(pk=1)
        .values_list(fields[asset], flat=True)
        .first()
    )
    if not data:
        raise Http404
    response = HttpResponse(bytes(data), content_type="image/png")
    response["X-Content-Type-Options"] = "nosniff"
    response["Cache-Control"] = "no-cache"
    return response
