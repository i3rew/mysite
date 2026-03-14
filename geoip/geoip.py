import os
from pathlib import Path

import geoip2.database
from geoip2.errors import AddressNotFoundError
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

db_path = Path(
    os.getenv("GEOIP_CITY_DB_PATH", str(BASE_DIR / "geoip" / "GeoLite2-City.mmdb"))
).expanduser()
if not db_path.is_absolute():
    db_path = BASE_DIR / db_path

lookup_ip = os.getenv("GEOIP_LOOKUP_IP", "8.8.8.8")

try:
    with geoip2.database.Reader(db_path) as reader:
        response = reader.city(lookup_ip)
        print(response.country.iso_code)
except FileNotFoundError:
    print(f"Database file not found at {db_path}")
except AddressNotFoundError:
    print("IP address not found in the database.")
except Exception as e:
    print(f"An error occurred: {e}")
