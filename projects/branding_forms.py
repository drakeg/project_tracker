import struct

from django import forms

from .models import InstallationBranding


class InstallationBrandingForm(forms.ModelForm):
    logo_upload = forms.FileField(required=False, help_text="PNG, up to 512 KB.")
    favicon_upload = forms.FileField(required=False, help_text="PNG, up to 64 KB.")
    clear_logo = forms.BooleanField(required=False)
    clear_favicon = forms.BooleanField(required=False)

    class Meta:
        model = InstallationBranding
        fields = ("product_name", "company_name", "accent_color")

    def clean(self):
        cleaned = super().clean()
        for asset, limit in (("logo", 524288), ("favicon", 65536)):
            field = f"{asset}_upload"
            upload = cleaned.get(field)
            if upload and cleaned.get(f"clear_{asset}"):
                self.add_error(field, "Choose upload or clear, not both.")
            elif upload:
                data = upload.read(limit + 1)
                if len(data) > limit or not valid_png_header(data):
                    self.add_error(field, "Upload a PNG within the stated size limit.")
                else:
                    setattr(self.instance, f"{asset}_png", data)
            elif cleaned.get(f"clear_{asset}"):
                setattr(self.instance, f"{asset}_png", b"")
        return cleaned


def valid_png_header(data):
    if len(data) < 33 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        return False
    width, height = struct.unpack(">II", data[16:24])
    return 0 < width <= 2048 and 0 < height <= 2048
