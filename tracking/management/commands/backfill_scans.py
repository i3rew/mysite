import csv
from datetime import datetime
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from tracking.models import ScanRecord

class Command(BaseCommand):
    help = (
        "Generate scans.csv and scans_map.html from existing ScanRecords. "
        "Optionally limit to scans on or before a given date."
    )

    def add_arguments(self, parser):  # corrected name
        parser.add_argument(
            "--until",
            type=str,
            help="Only include scans on or before this date (YYYY-MM-DD).",
        )

    def handle(self, *args, **options):
        until_str = options.get("until")
        until_date = None
        if until_str:
            try:
                until_date = datetime.strptime(until_str, "%Y-%m-%d").date()
            except ValueError:
                raise CommandError("Invalid date format for --until. Use YYYY-MM-DD.")

        csv_path = Path(settings.SCANS_CSV_PATH)
        map_path = Path(settings.SCANS_MAP_PATH)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        map_path.parent.mkdir(parents=True, exist_ok=True)

        self.stdout.write(f"Writing CSV to {csv_path}")
        qs = ScanRecord.objects.all()
        if until_date:
            qs = qs.filter(timestamp__date__lte=until_date)

        with csv_path.open("w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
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
            for r in qs:
                writer.writerow(
                    [
                        r.timestamp,
                        r.device_uuid,
                        r.ip_address,
                        r.ipv4_address,
                        r.ipv6_address,
                        r.device_type,
                        r.city,
                        r.country,
                        r.latitude,
                        r.longitude,
                    ]
                )
        self.stdout.write(self.style.SUCCESS(f"CSV written: {csv_path}"))

        try:
            import folium
        except ImportError as exc:
            raise CommandError(
                "folium is required to generate the scan map. Install requirements.txt first."
            ) from exc

        self.stdout.write(f"Generating map at {map_path}")
        records = ScanRecord.objects.exclude(latitude__isnull=True, longitude__isnull=True)
        if until_date:
            records = records.filter(timestamp__date__lte=until_date)

        m = folium.Map(location=[0, 0], zoom_start=2)
        coords = []
        for r in records:
            lat, lon = r.latitude, r.longitude
            if lat is None or lon is None:
                continue
            coords.append((lat, lon))
            folium.CircleMarker(
                location=[lat, lon],
                radius=6,
                popup=f"{r.timestamp} – {r.device_uuid}",
                fill=True,
                fill_opacity=0.7,
            ).add_to(m)

        if coords:
            m.fit_bounds(coords)

        m.save(str(map_path))
        self.stdout.write(self.style.SUCCESS(f"Map written: {map_path}"))
