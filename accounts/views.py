from django.contrib.auth import logout
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from utils.views import CreateModelMixin, XSSPreventionMixinViewSet

from .serializers import (
    AccountLoginSerializer,
    AccountSignupSerializer,
    AuthSerializer,
    UserSerializer,
)


class AccountSignupViewSet(XSSPreventionMixinViewSet, CreateModelMixin):
    http_method_names = ["post"]
    serializer_class = AccountSignupSerializer

    @extend_schema(description="Signup as a user")
    def create(self, request, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(AuthSerializer(user).data, status=status.HTTP_201_CREATED)


class AuthenticationViewSet(XSSPreventionMixinViewSet):
    serializer_class = AccountLoginSerializer

    @extend_schema(description="Login a user")
    @action(
        detail=False,
        methods=["POST"],
        permission_classes=[AllowAny],
        url_path="login",
        serializer_class=AccountLoginSerializer,
    )
    def login(self, request, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.perform_authentication(request)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @extend_schema(description="Logout the current user")
    @action(
        detail=False,
        methods=["GET"],
        permission_classes=[IsAuthenticated],
        url_path="logout",
    )
    def logout(self, request, **kwargs):
        logout(request)
        return Response(status=status.HTTP_200_OK)

    @extend_schema(description="Get current user's profile")
    @action(
        detail=False,
        methods=["GET"],
        permission_classes=[IsAuthenticated],
        url_path="me",
        serializer_class=UserSerializer,
    )
    def me(self, request, **kwargs):
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
