from pathlib import Path
import os

import requests
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

url = os.getenv("SPAM_TEST_URL") or os.getenv("PUBLIC_BASE_URL") or "http://127.0.0.1:8000"
request_count = int(os.getenv("SPAM_TEST_REQUESTS", "10"))
timeout = float(os.getenv("SPAM_TEST_TIMEOUT", "5"))

for i in range(request_count):
    r = requests.get(url, timeout=timeout)
    if r.status_code == 200:
        print(f"Request {i} succeeded.")
    else:
        print(f"Request {i} got status {r.status_code}")
