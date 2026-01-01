# pyright: reportAttributeAccessIssue=false, reportGeneralTypeIssues=false
from datetime import timedelta
from unittest.mock import patch

from django.test import override_settings
from django.utils import timezone

from core.models import ClickEvent, ShortURL
from utils.factories import UserFactory
from utils.helpers import TestCaseHelper


URLS_BASE = "/api/v1/urls/"


class TestShortenerAPI(TestCaseHelper):
    def test_user_can_create_short_url(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        response = self.client.post(
            URLS_BASE,
            data={"original_url": "https://example.com"},
        )
        self.assertEqual(response.status_code, 201)
        self.assertIn("short_code", response.data)
        self.assertIn("short_url", response.data)
        self.assertEqual(response.data["original_url"], "https://example.com")

        short_code = response.data["short_code"]
        assert 6 <= len(short_code) <= 8

        obj = ShortURL.objects.get(short_code=short_code)
        assert obj.user_id == user.uid

    def test_create_validates_url_scheme(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        response = self.client.post(
            URLS_BASE,
            data={"original_url": "ftp://x.com"},
        )
        self.assertEqual(response.status_code, 400)

    def test_user_can_create_custom_alias(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        response = self.client.post(
            URLS_BASE,
            data={
                "original_url": "https://example.com",
                "alias": "launch-2024",
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["short_code"], "launch-2024")

        obj = ShortURL.objects.get(short_code="launch-2024")
        assert obj.is_custom is True

    def test_reserved_alias_is_rejected(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        response = self.client.post(
            URLS_BASE,
            data={"original_url": "https://example.com", "alias": "admin"},
        )
        self.assertEqual(response.status_code, 400)

    def test_ttl_seconds_sets_expires_at(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        before = timezone.now()
        response = self.client.post(
            URLS_BASE,
            data={"original_url": "https://example.com", "ttl_seconds": 60},
        )
        self.assertEqual(response.status_code, 201)

        obj = ShortURL.objects.get(short_code=response.data["short_code"])
        assert obj.expires_at is not None
        assert (
            before + timedelta(seconds=50)
            <= obj.expires_at
            <= before + timedelta(seconds=70)
        )

    def test_alias_collision_is_rejected(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="my-alias",
            is_custom=True,
        )

        response = self.client.post(
            URLS_BASE,
            data={"original_url": "https://example2.com", "alias": "my-alias"},
        )
        self.assertEqual(response.status_code, 400)

    def test_generated_code_collision_retries(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="COLLIDE",
            is_custom=False,
        )

        with patch(
            "utils.shortener.generate_short_code",
            side_effect=["COLLIDE", "UNIQ123"],
        ):
            response = self.client.post(
                URLS_BASE,
                data={"original_url": "https://example2.com"},
            )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["short_code"], "UNIQ123")

    def test_list_is_paginated_and_scoped_to_user(self):
        user1 = UserFactory.create()
        user2 = UserFactory.create()

        ShortURL.objects.create(
            user=user1,
            original_url="https://a.com",
            short_code="A1a1a1a",
        )
        ShortURL.objects.create(
            user=user1,
            original_url="https://b.com",
            short_code="B2b2b2b",
        )
        ShortURL.objects.create(
            user=user2,
            original_url="https://c.com",
            short_code="C3c3c3c",
        )

        self.authenticate_user(user1)
        response = self.client.get(URLS_BASE)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        assert len(response.data["results"]) == 2

        response = self.client.get(f"{URLS_BASE}?limit=1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 2)
        assert len(response.data["results"]) == 1

    def test_user_cannot_access_other_users_url(self):
        user1 = UserFactory.create()
        user2 = UserFactory.create()

        ShortURL.objects.create(
            user=user2,
            original_url="https://example.com",
            short_code="PRIV123",
        )

        self.authenticate_user(user1)
        response = self.client.get(f"{URLS_BASE}PRIV123/")
        self.assertEqual(response.status_code, 404)

    def test_delete_deactivates_url(self):
        user = UserFactory.create()
        self.authenticate_user(user)

        obj = ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="DEL1234",
            is_active=True,
        )

        response = self.client.delete(f"{URLS_BASE}DEL1234/")
        self.assertEqual(response.status_code, 204)

        obj.refresh_from_db()
        assert obj.is_active is False


class TestRedirect(TestCaseHelper):
    @override_settings(FRONTEND_URL="https://short.example")
    def test_redirect_creates_click_event_and_increments_count(self):
        user = UserFactory.create()
        short_url = ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="RED1234",
            is_active=True,
        )

        response = self.client.get(
            "/RED1234/",
            REMOTE_ADDR="127.0.0.1",
            HTTP_REFERER="https://ref.example/",
            HTTP_USER_AGENT=(
                "Mozilla/5.0 (Windows NT 10.0) Chrome/120.0 Safari/537.36"
            ),
            follow=False,
        )
        assert response.status_code in (301, 302)
        assert response.get("Location") == "https://example.com"

        short_url.refresh_from_db()
        assert short_url.click_count == 1
        assert short_url.last_accessed_at is not None

        click = ClickEvent.objects.get(short_url=short_url)
        assert click.referrer == "https://ref.example/"
        assert click.country == "Local"
        assert click.browser == "Chrome"
        assert click.os == "Windows"

        # Second request should also work (cached path) and record click again
        response = self.client.get(
            "/RED1234/",
            REMOTE_ADDR="127.0.0.1",
            HTTP_REFERER="https://ref.example/",
            HTTP_USER_AGENT=(
                "Mozilla/5.0 (Windows NT 10.0) Chrome/120.0 Safari/537.36"
            ),
            follow=False,
        )
        assert response.status_code in (301, 302)

        short_url.refresh_from_db()
        assert short_url.click_count == 2
        assert ClickEvent.objects.filter(short_url=short_url).count() == 2

    def test_redirect_404_for_expired_or_inactive(self):
        user = UserFactory.create()

        ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="EXP1234",
            expires_at=timezone.now() - timedelta(seconds=1),
            is_active=True,
        )
        response = self.client.get("/EXP1234/", follow=False)
        assert response.status_code == 404

        ShortURL.objects.create(
            user=user,
            original_url="https://example.com",
            short_code="OFF1234",
            is_active=False,
        )
        response = self.client.get("/OFF1234/", follow=False)
        assert response.status_code == 404
