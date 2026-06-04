#!/usr/bin/env python3
"""Inspect an Odoo source tree or addon directory."""

from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Any


MANIFEST_NAMES = ("__manifest__.py", "__openerp__.py")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


def detect_release(root: Path) -> dict[str, Any]:
    candidates = [
        root / "odoo" / "release.py",
        root / "openerp" / "release.py",
        root / "release.py",
    ]
    for path in candidates:
        if not path.exists():
            continue
        text = read_text(path)
        result: dict[str, Any] = {"source": str(path)}
        version_match = re.search(r"^version\s*=\s*['\"]([^'\"]+)['\"]", text, re.MULTILINE)
        series_match = re.search(r"^series\s*=\s*['\"]([^'\"]+)['\"]", text, re.MULTILINE)
        info_match = re.search(r"^version_info\s*=\s*(\([^\n]+\)|\[[^\n]+\])", text, re.MULTILINE)
        if version_match:
            result["version"] = version_match.group(1)
        if series_match:
            result["series"] = series_match.group(1)
        if info_match:
            try:
                result["version_info"] = list(ast.literal_eval(info_match.group(1)))
            except Exception:
                result["version_info_raw"] = info_match.group(1)
        return result
    return {}


def parse_manifest(path: Path) -> dict[str, Any]:
    try:
        data = ast.literal_eval(read_text(path))
    except Exception as exc:
        return {"path": str(path), "parse_error": str(exc)}
    if not isinstance(data, dict):
        return {"path": str(path), "parse_error": "manifest is not a dict literal"}
    interesting = {
        "name",
        "version",
        "depends",
        "data",
        "demo",
        "assets",
        "installable",
        "application",
        "auto_install",
        "license",
    }
    output = {"path": str(path), "addon": path.parent.name}
    for key in sorted(interesting):
        if key in data:
            output[key] = data[key]
    return output


def find_manifests(root: Path, max_depth: int) -> list[Path]:
    manifests: list[Path] = []
    root_parts = len(root.parts)
    for name in MANIFEST_NAMES:
        for path in root.rglob(name):
            if any(part in {".git", "__pycache__", ".venv", "venv", "node_modules"} for part in path.parts):
                continue
            if len(path.parts) - root_parts > max_depth:
                continue
            manifests.append(path)
    return sorted(set(manifests))


def summarize(root: Path, max_depth: int) -> dict[str, Any]:
    manifests = [parse_manifest(path) for path in find_manifests(root, max_depth)]
    release = detect_release(root)
    dependencies: dict[str, list[str]] = {}
    for manifest in manifests:
        addon = manifest.get("addon")
        depends = manifest.get("depends")
        if isinstance(addon, str) and isinstance(depends, list):
            dependencies[addon] = [str(item) for item in depends]
    return {
        "root": str(root),
        "release": release,
        "manifest_count": len(manifests),
        "addons": manifests,
        "dependencies": dependencies,
    }


def print_human(data: dict[str, Any]) -> None:
    release = data.get("release") or {}
    print(f"Root: {data['root']}")
    if release:
        version = release.get("version") or release.get("series") or release.get("version_info") or "unknown"
        print(f"Odoo release: {version}")
        print(f"Release source: {release.get('source')}")
    else:
        print("Odoo release: unknown")
    print(f"Addon manifests: {data['manifest_count']}")
    for manifest in data["addons"]:
        name = manifest.get("name", manifest.get("addon"))
        version = manifest.get("version", "unknown")
        installable = manifest.get("installable", "unspecified")
        depends = ", ".join(manifest.get("depends", [])) if isinstance(manifest.get("depends"), list) else ""
        print(f"- {manifest.get('addon')}: {name} | version={version} | installable={installable}")
        if depends:
            print(f"  depends: {depends}")
        if "parse_error" in manifest:
            print(f"  parse_error: {manifest['parse_error']}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect an Odoo source tree or addon directory.")
    parser.add_argument("--root", default=".", help="Odoo repository, addons directory, or single addon path.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--max-depth", type=int, default=8, help="Maximum manifest search depth from root.")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        parser.error(f"root does not exist: {root}")
    data = summarize(root, args.max_depth)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print_human(data)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
