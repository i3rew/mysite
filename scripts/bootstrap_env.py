#!/usr/bin/env python3

from pathlib import Path
import secrets
import sys


BASE_DIR = Path(__file__).resolve().parents[1]
example_path = BASE_DIR / ".env.example"
env_path = BASE_DIR / ".env"


def main():
    if env_path.exists():
        print(f"{env_path} already exists. Refusing to overwrite it.")
        return 1

    if not example_path.exists():
        print(f"Missing template file: {example_path}")
        return 1

    replacements = {
        "DJANGO_SECRET_KEY": secrets.token_urlsafe(50),
        "SCAN_TOKEN": secrets.token_hex(16),
    }

    lines = []
    for raw_line in example_path.read_text(encoding="utf-8").splitlines():
        if "=" not in raw_line or raw_line.lstrip().startswith("#"):
            lines.append(raw_line)
            continue

        key, _, _ = raw_line.partition("=")
        key = key.strip()
        if key in replacements:
            lines.append(f"{key}={replacements[key]}")
        else:
            lines.append(raw_line)

    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (BASE_DIR / "runtime" / "exports").mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "runtime" / "generated").mkdir(parents=True, exist_ok=True)

    print(f"Created {env_path}")
    print("Review PUBLIC_BASE_URL, allowed hosts, and security flags before deploying.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
