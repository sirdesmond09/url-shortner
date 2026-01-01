from django.contrib import admin

from core.models import ClickEvent, ShortURL


@admin.register(ShortURL)
class ShortURLAdmin(admin.ModelAdmin):
    list_display = (
        "short_code",
        "original_url",
        "user",
        "is_active",
        "is_custom",
        "click_count",
        "expires_at",
        "created_at",
    )
    list_filter = ("is_active", "is_custom", "created_at", "expires_at")
    search_fields = ("short_code", "original_url", "user__email")
    readonly_fields = ("uid", "created_at", "updated_at", "last_accessed_at")
    ordering = ("-created_at",)
    list_per_page = 50

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "uid",
                    "user",
                    "short_code",
                    "original_url",
                    "is_custom",
                )
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "is_active",
                    "expires_at",
                    "click_count",
                    "last_accessed_at",
                )
            },
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ClickEvent)
class ClickEventAdmin(admin.ModelAdmin):
    list_display = (
        "short_url",
        "browser",
        "os",
        "country",
        "ip_address",
        "created_at",
    )
    list_filter = ("browser", "os", "country", "created_at")
    search_fields = (
        "short_url__short_code",
        "short_url__original_url",
        "ip_address",
        "referrer",
    )
    readonly_fields = ("uid", "created_at", "updated_at")
    ordering = ("-created_at",)
    list_per_page = 50

    fieldsets = (
        (
            "Basic Information",
            {
                "fields": (
                    "uid",
                    "short_url",
                )
            },
        ),
        (
            "Click Metadata",
            {
                "fields": (
                    "ip_address",
                    "country",
                    "browser",
                    "os",
                    "referrer",
                    "user_agent",
                )
            },
        ),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )
