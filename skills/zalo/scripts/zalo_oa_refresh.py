#!/usr/bin/env python3
"""Refresh a Zalo OA access token using OAuth v4.

Reads ZALO_APP_ID, ZALO_SECRET_KEY, and ZALO_OA_REFRESH_TOKEN from the environment.
By default, output redacts token values. Use --show-secrets only for secure local capture.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request


TOKEN_URL = "https://oauth.zaloapp.com/v4/oa/access_token"


def required_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def redact(value: object) -> object:
    if not isinstance(value, str):
        return value
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"


def redacted_payload(data: dict[str, object]) -> dict[str, object]:
    sensitive = {"access_token", "refresh_token"}
    return {key: (redact(value) if key in sensitive else value) for key, value in data.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh a Zalo OA OAuth token.")
    parser.add_argument("--dry-run", action="store_true", help="Print the request plan without calling Zalo.")
    parser.add_argument("--show-secrets", action="store_true", help="Print full token values. Use only for secure local capture.")
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    try:
        app_id = required_env("ZALO_APP_ID")
        secret_key = required_env("ZALO_SECRET_KEY")
        refresh_token = required_env("ZALO_OA_REFRESH_TOKEN")
    except RuntimeError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    form = {
        "refresh_token": refresh_token,
        "app_id": app_id,
        "grant_type": "refresh_token",
    }

    if args.dry_run:
        print(json.dumps({
            "url": TOKEN_URL,
            "method": "POST",
            "content_type": "application/x-www-form-urlencoded",
            "headers": {"secret_key": redact(secret_key)},
            "body": {**form, "refresh_token": redact(refresh_token)},
        }, indent=2))
        return 0

    body = urllib.parse.urlencode(form).encode("utf-8")
    request = urllib.request.Request(
        TOKEN_URL,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "secret_key": secret_key,
        },
    )

    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        print(raw, file=sys.stderr)
        return 1

    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        print(raw)
        return 0

    output = parsed if args.show_secrets else redacted_payload(parsed)
    print(json.dumps(output, ensure_ascii=False, indent=2))
    if not args.show_secrets and "refresh_token" in parsed:
        print("New refresh_token was returned but redacted. Capture securely with --show-secrets if you need to store it.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
