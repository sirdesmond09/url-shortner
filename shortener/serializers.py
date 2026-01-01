from datetime import timedelta

from django.conf import settings
from django.core.validators import URLValidator
from django.db import IntegrityError
from django.utils import timezone
from rest_framework import serializers

from core.models import ShortURL
from utils.shortener import create_short_url


class ShortURLCreateSerializer(serializers.ModelSerializer):
    alias = serializers.CharField(required=False, allow_blank=True)
    ttl_seconds = serializers.IntegerField(required=False, min_value=1)

    class Meta:
        model = ShortURL
        fields = [
            "original_url",
            "alias",
            "expires_at",
            "ttl_seconds",
        ]

    def validate_original_url(self, value: str):
        validator = URLValidator(schemes=["http", "https"])
        validator(value)
        return value

    def validate_alias(self, value: str):
        value = (value or "").strip()
        if not value:
            return ""
        if not ShortURL.is_valid_custom_alias(value):
            raise serializers.ValidationError(
                (
                    "Alias may only contain letters, numbers, '-' and '_' "
                    "(3-64 chars)."
                )
            )
        if ShortURL.is_reserved_alias(value):
            raise serializers.ValidationError("Alias is reserved.")
        return value

    def validate(self, attrs):
        ttl_seconds = attrs.pop("ttl_seconds", None)
        expires_at = attrs.get("expires_at")

        if ttl_seconds and expires_at:
            raise serializers.ValidationError(
                {
                    "expires_at": (
                        "Provide either expires_at or ttl_seconds, not both."
                    )
                }
            )

        if ttl_seconds:
            attrs["expires_at"] = timezone.now() + timedelta(
                seconds=ttl_seconds
            )

        return attrs

    def create(self, validated_data):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        if not user or not user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")

        alias = validated_data.pop("alias", "")
        try:
            return create_short_url(
                user=user,
                original_url=validated_data["original_url"],
                alias=alias or None,
                expires_at=validated_data.get("expires_at"),
            )
        except IntegrityError:
            if alias:
                raise serializers.ValidationError(
                    {"alias": "This alias is already in use."}
                )
            raise serializers.ValidationError(
                "Failed to generate a unique short code."
            )


class ShortURLSerializer(serializers.ModelSerializer):
    short_url = serializers.SerializerMethodField()

    class Meta:
        model = ShortURL
        fields = [
            "short_code",
            "short_url",
            "original_url",
            "is_active",
            "expires_at",
            "click_count",
            "created_at",
            "updated_at",
            "last_accessed_at",
        ]

    def get_short_url(self, instance: ShortURL) -> str:
        base_url = getattr(settings, "FRONTEND_URL", "").rstrip("/")
        return f"{base_url}/{instance.short_code}"
