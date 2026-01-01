import string

from django.db import models
from django.utils import timezone

from ..base import TimeStampUUIDModel
from ..accounts import User


class ShortURL(TimeStampUUIDModel):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="short_urls",
    )
    short_code = models.CharField(max_length=64, unique=True, db_index=True)
    original_url = models.URLField(max_length=2048)
    is_custom = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    last_accessed_at = models.DateTimeField(null=True, blank=True)
    click_count = models.PositiveBigIntegerField(default=0)

    class Meta:
        indexes = [
            models.Index(fields=["short_code"]),
            models.Index(fields=["user", "created_at"]),
        ]
        ordering = ["-created_at"]

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=["is_active", "updated_at"])

    @property
    def is_expired(self) -> bool:
        return bool(self.expires_at and self.expires_at <= timezone.now())

    @staticmethod
    def is_reserved_alias(value: str) -> bool:
        reserved = {
            "api",
            "admin",
            "schema",
            "health",
            "token",
            "static",
            "media",
        }
        return value.lower() in reserved

    @staticmethod
    def is_valid_custom_alias(value: str) -> bool:
        if not (3 <= len(value) <= 64):
            return False
        allowed = set(string.ascii_letters + string.digits + "-_")
        return all(ch in allowed for ch in value)


class ClickEvent(TimeStampUUIDModel):
    short_url = models.ForeignKey(
        ShortURL, on_delete=models.CASCADE, related_name="clicks"
    )
    referrer = models.TextField(blank=True, default="")
    user_agent = models.TextField(blank=True, default="")
    browser = models.CharField(max_length=50, blank=True, default="")
    os = models.CharField(max_length=50, blank=True, default="")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    country = models.CharField(max_length=64, blank=True, default="")

    class Meta:
        indexes = [
            models.Index(fields=["short_url", "created_at"]),
        ]
        ordering = ["-created_at"]
