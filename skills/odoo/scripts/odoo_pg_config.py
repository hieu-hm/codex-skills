#!/usr/bin/env python3
"""Inspect Odoo PostgreSQL connection settings without printing passwords."""

from __future__ import annotations

import argparse
import configparser
import json
import os
from pathlib import Path
from typing import Any


CONFIG_NAMES = ("odoo.conf", "openerp-server.conf", "odoo.cfg")
KEYS = ("db_host", "db_port", "db_user", "db_password", "db_name", "dbfilter")
ENV_MAP = {
    "PGHOST": "db_host",
    "PGPORT": "db_port",
    "PGUSER": "db_user",
    "PGPASSWORD": "db_password",
    "PGDATABASE": "db_name",
    "HOST": "db_host",
    "PORT": "db_port",
    "USER": "db_user",
    "PASSWORD": "db_password",
    "DB_NAME": "db_name",
}


def redact(value: str | None) -> str | None:
    if not value:
        return value
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:3]}...{value[-3:]}"


def find_configs(root: Path, max_depth: int) -> list[Path]:
    root_parts = len(root.parts)
    configs: list[Path] = []
    for name in CONFIG_NAMES:
        for path in root.rglob(name):
            if any(part in {".git", "__pycache__", ".venv", "venv", "node_modules"} for part in path.parts):
                continue
            if len(path.parts) - root_parts > max_depth:
                continue
            configs.append(path)
    return sorted(set(configs))


def read_config(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if not re_has_section_header(text):
        text = "[options]\n" + text
    parser = configparser.ConfigParser()
    parser.read_string(text)
    section = "options" if parser.has_section("options") else parser.sections()[0] if parser.sections() else ""
    values: dict[str, Any] = {"source": str(path), "values": {}}
    if section:
        values["section"] = section
        for key in KEYS:
            if parser.has_option(section, key):
                raw = parser.get(section, key)
                values["values"][key] = redact(raw) if key == "db_password" else raw
                if key == "db_password":
                    values["password_set"] = bool(raw)
    return values


def re_has_section_header(text: str) -> bool:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(("#", ";")):
            continue
        return stripped.startswith("[") and stripped.endswith("]")
    return False


def read_env() -> dict[str, Any]:
    values: dict[str, str] = {}
    sources: dict[str, str] = {}
    for env_name, key in ENV_MAP.items():
        value = os.environ.get(env_name)
        if value and key not in values:
            values[key] = redact(value) if key == "db_password" else value
            sources[key] = env_name
    return {"source": "environment", "values": values, "env_sources": sources, "password_set": "db_password" in values}


def psql_hint(values: dict[str, Any]) -> str:
    host = values.get("db_host") or "<host>"
    port = values.get("db_port") or "5432"
    user = values.get("db_user") or "<user>"
    db_name = values.get("db_name") or "<database>"
    return f"psql -h {host} -p {port} -U {user} -d {db_name}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect Odoo PostgreSQL config without exposing passwords.")
    parser.add_argument("--root", default=".", help="Directory to search for Odoo config files.")
    parser.add_argument("--config", action="append", default=[], help="Explicit Odoo config file path. Can be repeated.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--max-depth", type=int, default=6)
    args = parser.parse_args()

    paths = [Path(item).resolve() for item in args.config]
    if not paths:
        root = Path(args.root).resolve()
        if not root.exists():
            parser.error(f"root does not exist: {root}")
        paths = find_configs(root, args.max_depth)

    configs = []
    for path in paths:
        if path.exists():
            configs.append(read_config(path))

    env = read_env()
    primary_values = configs[0]["values"] if configs else env["values"]
    result = {
        "configs_found": len(configs),
        "configs": configs,
        "environment": env,
        "psql_hint": psql_hint(primary_values),
        "safety": "Default to BEGIN READ ONLY before inspection queries; do not print or paste passwords.",
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Config files found: {len(configs)}")
        for item in configs:
            print(f"- {item['source']}")
            for key, value in item.get("values", {}).items():
                print(f"  {key}: {value}")
            if item.get("password_set"):
                print("  password: set (redacted)")
        if env["values"]:
            print("Environment values:")
            for key, value in env["values"].items():
                print(f"  {key}: {value} ({env['env_sources'][key]})")
        print("psql hint: " + result["psql_hint"])
        print(result["safety"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
