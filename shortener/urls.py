from rest_framework.routers import SimpleRouter

from .views import ShortURLViewSet

app_name = "shortener"

router = SimpleRouter()
router.register("", ShortURLViewSet, "urls")

urlpatterns = router.urls


