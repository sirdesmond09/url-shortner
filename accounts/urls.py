from rest_framework.routers import SimpleRouter

from .views import (
    AccountSignupViewSet,
    AuthenticationViewSet,
)

app_name = "accounts"

router = SimpleRouter()

router.register("signup", AccountSignupViewSet, "signup")
router.register("auth", AuthenticationViewSet, "auth")

urlpatterns = [*router.urls]
