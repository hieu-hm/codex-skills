#!/usr/bin/env python3
"""Small generic helper for Zalo OA OpenAPI requests."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path


DEFAULT_BASE = "https://openapi.zalo.me"


def load_body(args: argparse.Namespace) -> bytes | None:
    if args.json_file:
        text = Path(args.json_file).read_text(encoding="utf-8")
        json.loads(text)
        return text.encode("utf-8")
    if args.data:
        return args.data.encode("utf-8")
    return None


def parse_header(values: list[str]) -> dict[str, str]:
    headers: dict[str, str] = {}
    for value in values:
        if ":" not in value:
            raise ValueError(f"Invalid header {value!r}; expected Name:Value")
        name, header_value = value.split(":", 1)
        headers[name.strip()] = header_value.strip()
    return headers


def build_url(endpoint: str) -> str:
    if endpoint.startswith("http://") or endpoint.startswith("https://"):
        return endpoint
    base = os.environ.get("ZALO_API_BASE", DEFAULT_BASE).rstrip("/")
    path = endpoint if endpoint.startswith("/") else f"/{endpoint}"
    return urllib.parse.urljoin(base + "/", path.lstrip("/"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Call a Zalo OA API endpoint.")
    parser.add_argument("method", choices=["GET", "POST", "PUT", "PATCH", "DELETE"])
    parser.add_argument("endpoint", help="Absolute URL or path such as /v3.0/oa/profile")
    parser.add_argument("--json", dest="json_file", help="Path to a JSON request body file.")
    parser.add_argument("--data", help="Raw request body string.")
    parser.add_argument("--header", action="append", default=[], help="Extra header in Name:Value format.")
    parser.add_argument("--auth-header", default="access_token", help="Header name for ZALO_OA_ACCESS_TOKEN.")
    parser.add_argument("--bearer", action="store_true", help="Use Authorization: Bearer <token> instead of the selected auth header.")
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()

    try:
        body = load_body(args)
        headers = parse_header(args.header)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2

    token = os.environ.get("ZALO_OA_ACCESS_TOKEN")
    if token:
        if args.bearer:
            headers.setdefault("Authorization", f"Bearer {token}")
        else:
            headers.setdefault(args.auth_header, token)
    elif args.auth_header:
        print("ZALO_OA_ACCESS_TOKEN is not set; sending request without token header.", file=sys.stderr)

    if body is not None:
        headers.setdefault("Content-Type", "application/json")
    headers.setdefault("Accept", "application/json")

    request = urllib.request.Request(
        build_url(args.endpoint),
        data=body,
        method=args.method,
        headers=headers,
    )

    try:
        with urllib.request.urlopen(request, timeout=args.timeout) as response:
            text = response.read().decode("utf-8", errors="replace")
            print(text)
            return 0
    except urllib.error.HTTPError as exc:
        text = exc.read().decode("utf-8", errors="replace")
        print(text, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
