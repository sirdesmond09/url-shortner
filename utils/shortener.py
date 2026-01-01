# pyright: reportAttributeAccessIssue=false, reportUnknownMemberType=false
# pyright: reportGeneralTypeIssues=false
import ipaddress
import secrets
import string

import requests
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from core.models import ClickEvent, ShortURL
from utils.exceptions import CustomAPIException


def generate_short_code(length: int = 7) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def create_short_url(
    *,
    user,
    original_url: str,
    alias: str | None = None,
    expires_at=None,
    code_length: int = 7,
    max_attempts: int = 10,
):
    """
    Create a ShortURL with collision handling.

    Relies on DB unique constraint and retries on IntegrityError
    (no pre-check exists query).
    """
    if alias:
        return ShortURL.objects.create(
            user=user,
            original_url=original_url,
            short_code=alias,
            is_custom=True,
            expires_at=expires_at,
        )

    for _ in range(max_attempts):
        code = generate_short_code(code_length)
        try:
            with transaction.atomic():
                return ShortURL.objects.create(
                    user=user,
                    original_url=original_url,
                    short_code=code,
                    is_custom=False,
                    expires_at=expires_at,
                )
        except IntegrityError:
            continue

    raise CustomAPIException("Failed to generate a unique short code.")


def get_client_ip(request) -> str | None:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def parse_user_agent(user_agent: str) -> tuple[str, str]:
    ua = (user_agent or "").lower()

    browser = "Unknown"
    if "chrome/" in ua and "edg/" not in ua and "opr/" not in ua:
        browser = "Chrome"
    elif "edg/" in ua:
        browser = "Edge"
    elif "opr/" in ua or "opera" in ua:
        browser = "Opera"
    elif "firefox/" in ua:
        browser = "Firefox"
    elif "safari/" in ua and "chrome/" not in ua:
        browser = "Safari"

    os_name = "Unknown"
    if "windows nt" in ua:
        os_name = "Windows"
    elif "mac os x" in ua and "iphone" not in ua and "ipad" not in ua:
        os_name = "macOS"
    elif "android" in ua:
        os_name = "Android"
    elif "iphone" in ua or "ipad" in ua:
        os_name = "iOS"
    elif "linux" in ua:
        os_name = "Linux"

    return browser, os_name


def get_country_for_ip(ip_address: str | None) -> str:
    if not ip_address:
        return "Unknown"

    try:
        ip_obj = ipaddress.ip_address(ip_address)
        if ip_obj.is_private or ip_obj.is_loopback:
            return "Local"
    except ValueError:
        return "Unknown"

    cache_key = f"geoip:country:{ip_address}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    try:
        resp = requests.get(
            f"http://ip-api.com/json/{ip_address}",
            timeout=0.6,
        )
        data = resp.json() if resp.ok else {}
        country = (
            data.get("country") if data.get("status") == "success" else None
        ) or "Unknown"
        cache.set(cache_key, country, timeout=60 * 60 * 24)
        return country
    except Exception:
        return "Unknown"


def record_click(request, short_url_uid: str) -> None:
    ip_address = get_client_ip(request)
    referrer = request.META.get("HTTP_REFERER", "") or ""
    user_agent = request.META.get("HTTP_USER_AGENT", "") or ""
    browser, os_name = parse_user_agent(user_agent)
    country = get_country_for_ip(ip_address)

    with transaction.atomic():
        ClickEvent.objects.create(
            short_url_id=short_url_uid,
            ip_address=ip_address,
            referrer=referrer,
            user_agent=user_agent,
            browser=browser,
            os=os_name,
            country=country,
        )
        ShortURL.objects.filter(uid=short_url_uid).update(
            click_count=F("click_count") + 1,
            last_accessed_at=timezone.now(),
        )
