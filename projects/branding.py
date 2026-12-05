from .models import InstallationBranding


def branding_context(request):
    branding = InstallationBranding.objects.filter(pk=1).first()
    return {"branding": branding or InstallationBranding()}
