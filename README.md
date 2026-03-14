# QR Code Logging App

This repository contains a Django-based QR code logging app. The repo is configured for public publication: secrets are environment-driven, generated data is gitignored, and development defaults are local-only.

## Secure local setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Generate a local `.env` file with fresh secrets:

```bash
python scripts/bootstrap_env.py
```

4. Optional: download MaxMind GeoLite2 databases and place them in `geoip/` if you want GeoIP lookups to work locally. Do not commit the `.mmdb` files.
5. Apply migrations:

```bash
python manage.py migrate
```

6. Start the development server:

```bash
python manage.py runserver
```

## Configuration notes

- `DJANGO_SECRET_KEY` and `SCAN_TOKEN` are required and must stay out of version control.
- `DJANGO_DEBUG` defaults to `False` in code. The sample local `.env` enables it only for development.
- `PUBLIC_BASE_URL` controls generated QR code URLs and Open Graph metadata.
- `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS` should be set explicitly for deployment.
- `TRUST_PROXY_HEADERS` must remain `False` unless the app is actually behind a trusted reverse proxy or CDN.
- `EXPORT_SCANS_ON_SAVE` is disabled by default. Generated exports go to `runtime/exports/` when enabled.

## Data handling

- The app stores scan metadata such as IP addresses, device UUIDs, user-agent strings, and optional GeoIP-derived location data.
- `db.sqlite3`, CSV exports, generated QR images, map HTML, and local GeoIP databases are intentionally excluded from git.
- If you have previously used real secrets or real scan data with this project, rotate those credentials before publishing.
