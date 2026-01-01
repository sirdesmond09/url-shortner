from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import User
from utils.exceptions import AuthFailureException


class AuthSerializer(serializers.Serializer):
    class Meta:
        token_class = RefreshToken

    def get_token(self, instance: User):
        if not isinstance(instance, User):
            raise AuthFailureException
        return self.Meta.token_class.for_user(instance)

    def to_representation(self, instance: User):
        token = self.get_token(instance)
        return {
            "uid": instance.uid,
            "refresh": str(token),
            "access": str(token.access_token),
            "email": instance.email,
            "first_name": instance.first_name,
            "last_name": instance.last_name,
        }


class AccountSignupSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "first_name",
            "last_name",
        ]
        extra_kwargs = {"password": {"write_only": True}}

    def validate_password(self, value):
        validate_password(value)
        return value

    def to_internal_value(self, data):
        data = data.copy()
        validated_data = {}
        for field in self.fields:
            if field not in data:
                continue
            value = str(data[field]).strip()
            if field == "password":
                validated_data[field] = value
            elif field in ("first_name", "last_name"):
                validated_data[field] = value.title()
            else:
                validated_data[field] = value.lower()
        return super().to_internal_value(validated_data)

    @transaction.atomic
    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class AccountLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)

    def validate_email(self, value):
        return value.lower().strip()

    def perform_authentication(self, request):
        user = authenticate(
            email=self.validated_data["email"],
            password=self.validated_data["password"],
        )
        if not user:
            raise AuthFailureException
        self.instance = user
        return user

    def to_representation(self, instance: User):
        return AuthSerializer(instance).data


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["uid", "email", "first_name", "last_name", "created_at"]
