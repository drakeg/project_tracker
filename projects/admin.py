from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .branding_forms import InstallationBrandingForm
from .models import (
    Alignment,
    Comment,
    Contact,
    DeveloperAPIKey,
    DTContact,
    InstallationBranding,
    Keyword,
    MaturityModel,
    Status,
    Task,
    Tracker,
    Update,
)


@admin.register(Tracker)
class TrackerAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "status",
        "task",
        "contact",
        "dtcontact",
        "start_date",
        "end_date",
        "create_date",
    )
    list_filter = ("status", "task", "alignment", "maturitymodel")
    search_fields = (
        "title",
        "contact__contact_fname",
        "contact__contact_lname",
        "dtcontact__dtcontact_fname",
        "dtcontact__dtcontact_lname",
        "keywords__keyword_text",
    )
    date_hierarchy = "create_date"
    filter_horizontal = ("keywords",)


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        "contact_lname",
        "contact_fname",
        "contact_username",
        "contact_email",
        "contact_phone",
    )
    search_fields = (
        "contact_fname",
        "contact_lname",
        "contact_username",
        "contact_email",
        "contact_phone",
    )


@admin.register(DTContact)
class DTContactAdmin(admin.ModelAdmin):
    list_display = ("dtcontact_lname", "dtcontact_fname", "dtcontact_phone")
    search_fields = ("dtcontact_fname", "dtcontact_lname", "dtcontact_phone")


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("comment_date", "comment_user", "comment_tracker", "comment_text")
    list_filter = ("comment_date",)
    search_fields = (
        "comment_text",
        "comment_user__contact_fname",
        "comment_user__contact_lname",
        "comment_tracker__title",
    )
    date_hierarchy = "comment_date"


@admin.register(Update)
class UpdateAdmin(admin.ModelAdmin):
    list_display = ("update_date", "update_user", "update_tracker", "update_text")
    list_filter = ("update_date",)
    search_fields = (
        "update_text",
        "update_user__contact_fname",
        "update_user__contact_lname",
        "update_tracker__title",
    )
    date_hierarchy = "update_date"


admin.site.register(Task)
admin.site.register(Status)
admin.site.register(Keyword)
admin.site.register(Alignment)
admin.site.register(MaturityModel)


@admin.register(DeveloperAPIKey)
class DeveloperAPIKeyAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "owner",
        "plan",
        "is_active",
        "prefix",
        "last_used_at",
        "created_at",
    )
    list_filter = ("plan", "is_active")
    search_fields = ("name", "owner__username", "prefix")
    readonly_fields = ("prefix", "key_hash", "last_used_at", "created_at")


@admin.register(InstallationBranding)
class InstallationBrandingAdmin(admin.ModelAdmin):
    form = InstallationBrandingForm
    readonly_fields = ("saved_preview",)
    fields = (
        "product_name",
        "company_name",
        "accent_color",
        "logo_upload",
        "clear_logo",
        "favicon_upload",
        "clear_favicon",
        "reset_branding",
        "saved_preview",
    )

    @admin.display(description="Saved branding preview")
    def saved_preview(self, obj):
        if not obj or obj._state.adding:
            return "Save branding to see a preview."
        logo = ""
        if obj.logo_png:
            logo = format_html(
                '<img src="{}" alt="" style="max-height:48px;max-width:160px">',
                reverse("branding-asset", args=["logo"]),
            )
        return format_html(
            '<div style="border:1px solid #888;padding:12px">{} <strong>{}</strong>'
            "<p>{}</p><p>Accent: {}</p></div>",
            logo,
            obj.product_name,
            obj.company_name,
            obj.accent_color,
        )

    def has_add_permission(self, request):
        return (
            super().has_add_permission(request)
            and not InstallationBranding.objects.exists()
        )

    def has_delete_permission(self, request, obj=None):
        return False
