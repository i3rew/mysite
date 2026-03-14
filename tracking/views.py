import logging
import uuid
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.http import (
    HttpRequest,
    HttpResponse,
    HttpResponseForbidden,
)
from django.shortcuts import render, redirect
from django.utils import timezone
from django.contrib.gis.geoip2 import GeoIP2
from user_agents import parse

from .models import ScanRecord, ScanCounter

logger = logging.getLogger(__name__)

# How many times one device (UUID) may scan per hour:
MAX_SCANS_PER_UUID_PER_HOUR = 10
# How many times one IP may scan per hour:
MAX_SCANS_PER_IP_PER_HOUR = 100

# Cookie settings:
COOKIE_NAME = "device_id"
# 1 year = 365 days
COOKIE_MAX_AGE = 365 * 24 * 3600  # seconds


def home(request):
    return HttpResponse("Hello, world!")


def get_client_ip(request):
    """
    Return the visitor's IP address.
    Proxy headers are only trusted when explicitly enabled.
    """
    if settings.TRUST_PROXY_HEADERS:
        cf_ip = request.META.get("HTTP_CF_CONNECTING_IP")
        if cf_ip:
            return cf_ip.split(",")[0].strip()

        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        if xff:
            return xff.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR", "")


def scan_redirect(request: HttpRequest, token):
    """
    1) Validate the token.
    2) Rate-limit by UUID and by IP.
    3) Capture client IP (IPv4 or IPv6).
    4) Issue/read a per-device UUID cookie.
    5) Record ScanRecord (ip_address, ipv4/ipv6, device_uuid, user_agent, device_type, geo).
    6) Increment global counter.
    7) Redirect back to qr_index (cookie is set if new).
    """

    # 1) Validate the scan token
    if token != settings.SCAN_TOKEN:
        return HttpResponseForbidden("Invalid scan token")

    # 2) Determine the real visitor IP (not Cloudflare’s)
    client_ip = get_client_ip(request)

    # 3) Issue/read a per-device UUID via cookie
    device_uuid = request.COOKIES.get(COOKIE_NAME)
    if not device_uuid:
        # First time seeing this browser: generate a new UUID.
        device_uuid = str(uuid.uuid4())

    # 4) Rate-limit checks
    one_hour_ago = timezone.now() - timedelta(hours=1)
    recent_uuid_count = ScanRecord.objects.filter(
        device_uuid=device_uuid,
        timestamp__gte=one_hour_ago,
    ).count()

    if recent_uuid_count >= MAX_SCANS_PER_UUID_PER_HOUR:
        return HttpResponse(
            "Too many scans from your device in the last hour. Please try again later.",
            status=429,
        )

    recent_ip_count = ScanRecord.objects.filter(
        ip_address=client_ip,
        timestamp__gte=one_hour_ago,
    ).count()

    if recent_ip_count >= MAX_SCANS_PER_IP_PER_HOUR:
        return HttpResponse(
            "Too many scans from your network in the last hour. Please try again later.",
            status=429,
        )

    # 5) Parse IPv4 vs. IPv6 from the raw client_ip
    ipv4 = None
    ipv6 = None

    if client_ip.startswith("::ffff:"):
        # IPv6-mapped IPv4, e.g. "::ffff:203.0.113.5".
        possible_ipv4 = client_ip.split("::ffff:")[-1]
        if "." in possible_ipv4:
            ipv4 = possible_ipv4
    elif ":" in client_ip:
        ipv6 = client_ip
    elif "." in client_ip:
        ipv4 = client_ip

    # 6) User-agent to device type.
    user_agent = request.META.get("HTTP_USER_AGENT", "<unknown>")
    ua_obj = parse(user_agent)
    device = "Mobile" if ua_obj.is_mobile else "Tablet" if ua_obj.is_tablet else "PC"

    # 7) Create a ScanRecord entry
    record = ScanRecord.objects.create(
        ip_address=client_ip,
        ipv4_address=ipv4,
        ipv6_address=ipv6,
        device_uuid=device_uuid,
        user_agent=user_agent,
        device_type=device,
    )

    # 8) GeoIP lookup (prefer IPv4, else IPv6, else raw)
    lookup_ip = ipv4 or ipv6 or client_ip
    if lookup_ip:
        try:
            g = GeoIP2()
            location = g.city(lookup_ip)
            record.city = location.get("city", "") or ""
            record.country = location.get("country_name", "") or ""
            record.latitude = location.get("latitude")
            record.longitude = location.get("longitude")
            record.save(update_fields=["city", "country", "latitude", "longitude"])
        except Exception:
            logger.debug("GeoIP lookup skipped or failed for the current scan.", exc_info=settings.DEBUG)

    # 9) Increment global ScanCounter
    with transaction.atomic():
        counter_obj, _ = ScanCounter.objects.get_or_create(pk=1, defaults={"count": 0})
        counter_obj.count += 1
        counter_obj.save()

    # 10) Prepare redirect response & set cookie if new
    response = redirect("qr_index")
    if request.COOKIES.get(COOKIE_NAME) != device_uuid:
        response.set_cookie(
            COOKIE_NAME,
            device_uuid,
            max_age=COOKIE_MAX_AGE,
            httponly=True,
            secure=settings.SESSION_COOKIE_SECURE,
            samesite="Lax",
        )
    return response


def qr_index(request):
    """
    Render the QR landing-page template with the OG meta tags,
    showing the global scan count, but not incrementing here.
    """
    try:
        current_count = ScanCounter.objects.get(pk=1).count
    except ScanCounter.DoesNotExist:
        current_count = 0

    return render(
        request,
        "tracking/index.html",
        {
            "scan_count": current_count,
            "scan_text": f"{current_count}",
            "public_base_url": settings.PUBLIC_BASE_URL or request.build_absolute_uri("/").rstrip("/"),
        },
    )
