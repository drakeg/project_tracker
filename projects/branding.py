import re

from .models import InstallationBranding


def branding_context(request):
    branding = InstallationBranding.objects.filter(pk=1).first()
    branding = branding or InstallationBranding()
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", branding.accent_color):
        branding.accent_color = "#2457A7"
    return {"branding": branding}
