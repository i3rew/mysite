import csv
import logging
from pathlib import Path

from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import ScanRecord

logger = logging.getLogger(__name__)


def append_scan_export(instance):
    csv_path = Path(settings.SCANS_CSV_PATH)
    csv_path.parent.mkdir(parents=True, exist_ok=True)

    write_header = not csv_path.exists()
    with csv_path.open("a", newline="", encoding="utf-8") as file_handle:
        writer = csv.writer(file_handle)
        if write_header:
            writer.writerow(
                [
                    "timestamp",
                    "device_uuid",
                    "ip_address",
                    "ipv4_address",
                    "ipv6_address",
                    "device_type",
                    "city",
                    "country",
                    "latitude",
                    "longitude",
                ]
            )
        writer.writerow(
            [
                instance.timestamp,
                instance.device_uuid,
                instance.ip_address,
                instance.ipv4_address,
                instance.ipv6_address,
                instance.device_type,
                instance.city,
                instance.country,
                instance.latitude,
                instance.longitude,
            ]
        )


def rebuild_scan_map():
    try:
        import folium
    except ImportError:
        logger.warning("folium is not installed; skipping scan map export.")
        return

    map_path = Path(settings.SCANS_MAP_PATH)
    map_path.parent.mkdir(parents=True, exist_ok=True)

    records = ScanRecord.objects.exclude(latitude__isnull=True, longitude__isnull=True)
    scan_map = folium.Map(location=[0, 0], zoom_start=2)

    coords = []
    for record in records:
        if record.latitude is None or record.longitude is None:
            continue
        coords.append((record.latitude, record.longitude))
        folium.CircleMarker(
            location=[record.latitude, record.longitude],
            radius=6,
            popup=f"{record.timestamp} - {record.device_uuid}",
            fill=True,
            fill_opacity=0.7,
        ).add_to(scan_map)

    if coords:
        scan_map.fit_bounds(coords)

    scan_map.save(str(map_path))


@receiver(post_save, sender=ScanRecord)
def export_and_plot_scan(sender, instance, created, **kwargs):
    if not created or not settings.EXPORT_SCANS_ON_SAVE:
        return
    append_scan_export(instance)
    rebuild_scan_map()
