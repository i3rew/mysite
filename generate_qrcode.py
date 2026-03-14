from pathlib import Path
import os

import qrcode
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

scan_token = os.getenv("SCAN_TOKEN")
if not scan_token:
    raise SystemExit("Set SCAN_TOKEN in your environment or .env file before generating a QR code.")

public_base_url = os.getenv("PUBLIC_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
output_path = Path(
    os.getenv(
        "QR_CODE_OUTPUT_PATH",
        str(BASE_DIR / "runtime" / "generated" / "qr-code.png"),
    )
).expanduser()
if not output_path.is_absolute():
    output_path = BASE_DIR / output_path
output_path.parent.mkdir(parents=True, exist_ok=True)

url = f"{public_base_url}/scan/{scan_token}"
img = qrcode.make(url)
img.save(output_path)

print(f"Wrote QR code to {output_path}")
print(f"Scan URL: {url}")
