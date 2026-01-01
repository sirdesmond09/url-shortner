from django.core.cache import cache
from django.http import Http404, HttpResponseRedirect
from django.utils import timezone
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.response import Response

from core.models import ShortURL
from utils.paginators import CustomLimitOffsetPagination
from utils.shortener import record_click
from utils.views import CRUDViewSet, PublicViewSet

from .serializers import ShortURLCreateSerializer, ShortURLSerializer


@extend_schema_view(
    list=extend_schema(
        description="List current user's shortened URLs (paginated)"
    ),
    create=extend_schema(description="Create a short URL"),
    retrieve=extend_schema(description="Get URL details"),
    destroy=extend_schema(description="Delete/deactivate a URL"),
)
class ShortURLViewSet(CRUDViewSet):
    serializer_class = ShortURLSerializer
    pagination_class = CustomLimitOffsetPagination
    queryset = ShortURL.objects.all()
    lookup_field = "short_code"

    def get_queryset(self):
        return self.queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == "create":
            return ShortURLCreateSerializer
        return ShortURLSerializer

    def perform_destroy(self, instance):
        instance.deactivate()

    def create(self, request, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()
        return Response(
            ShortURLSerializer(instance, context={"request": request}).data,
            status=status.HTTP_201_CREATED,
        )


class RedirectViewSet(PublicViewSet):
    """
    Public viewset for handling short URL redirects.
    Excluded from API docs as it returns HTTP redirects, not JSON responses.
    """

    @extend_schema(exclude=True)
    def redirect(self, request, short_code: str, **kwargs):
        """
        Redirect to the original URL for the given short code.
        Tracks click metadata and caches the URL for performance.
        """
        cache_key = f"short-url:{short_code}"
        cached = cache.get(cache_key)
        now = timezone.now()

        if cached:
            original_url = cached.get("original_url")
            expires_at = cached.get("expires_at")
            is_active = cached.get("is_active", True)
            short_url_uid = cached.get("uid")

            if not is_active or (expires_at and expires_at <= now):
                raise Http404

            if original_url and short_url_uid:
                record_click(request, short_url_uid)
                return HttpResponseRedirect(original_url)

        try:
            short_url = ShortURL.objects.get(
                short_code=short_code,
                is_active=True,
            )
        except ShortURL.DoesNotExist:
            raise Http404

        if short_url.expires_at and short_url.expires_at <= now:
            raise Http404

        cache.set(
            cache_key,
            {
                "uid": str(short_url.uid),
                "original_url": short_url.original_url,
                "expires_at": short_url.expires_at,
                "is_active": short_url.is_active,
            },
            timeout=300,
        )

        record_click(request, str(short_url.uid))
        return HttpResponseRedirect(short_url.original_url)
