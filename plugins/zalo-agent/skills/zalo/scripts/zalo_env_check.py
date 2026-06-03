#!/usr/bin/env python3
"""Check local Zalo-related environment variables without printing secrets."""

from __future__ import annotations

import argparse
import os
from typing import Iterable


PROFILES = {
    "oa": ["ZALO_APP_ID", "ZALO_SECRET_KEY", "ZALO_OA_ACCESS_TOKEN", "ZALO_OA_REFRESH_TOKEN"],
    "request": ["ZALO_OA_ACCESS_TOKEN"],
    "refresh": ["ZALO_APP_ID", "ZALO_SECRET_KEY", "ZALO_OA_REFRESH_TOKEN"],
}


def redact(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}...{value[-4:]}"


def iter_vars(profile: str) -> Iterable[str]:
    seen: set[str] = set()
    for name in PROFILES[profile]:
        seen.add(name)
        yield name
    if "ZALO_API_BASE" not in seen:
        yield "ZALO_API_BASE"


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Zalo env vars without exposing secret values.")
    parser.add_argument("--profile", choices=sorted(PROFILES), default="oa")
    args = parser.parse_args()

    missing: list[str] = []
    for name in iter_vars(args.profile):
        value = os.environ.get(name, "")
        required = name in PROFILES[args.profile]
        status = "set" if value else ("missing" if required else "unset")
        suffix = f" ({redact(value)})" if value else ""
        print(f"{name}: {status}{suffix}")
        if required and not value:
            missing.append(name)

    if missing:
        print("")
        print("Missing required variables: " + ", ".join(missing))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
