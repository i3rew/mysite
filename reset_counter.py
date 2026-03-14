#!/usr/bin/env python3

import os
from pathlib import Path

import django
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "mysite.settings")

django.setup()

from tracking.models import ScanCounter  # noqa: E402


counter, _ = ScanCounter.objects.get_or_create(pk=1, defaults={"count": 0})
counter.count = 0
counter.save(update_fields=["count"])

print("Scan counter reset to 0.")
