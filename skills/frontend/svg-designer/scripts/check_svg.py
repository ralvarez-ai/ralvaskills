#!/usr/bin/env python3
"""Stdlib SVG quality and security checker for pure-vector masters."""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

VIEWBOX_RE = re.compile(r"^\s*(-?\d*\.?\d+(?:[eE][+-]?\d+)?[\s,]+){3}(-?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*$")
HTTP_RE = re.compile(r"https?://", re.IGNORECASE)
DATA_IMG_RE = re.compile(r"data\s*:\s*image/", re.IGNORECASE)
JS_URI_RE = re.compile(r"javascript\s*:", re.IGNORECASE)
ALLOWED_XMLNS = {
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/1999/xlink",
}


def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def collect_svgs(targets: list[str]) -> list[Path]:
    files: list[Path] = []
    for raw in targets:
        path = Path(raw)
        if path.is_dir():
            files.extend(sorted(path.rglob("*.svg")))
        else:
            files.append(path)
    return files


def check_svg(path: Path, allow_text: bool, allow_external: bool, max_kb: float | None) -> tuple[bool, str]:
    if not path.exists():
        return False, f"FAIL {path}: file not found"

    raw = path.read_text(encoding="utf-8", errors="replace")
    size_bytes = path.stat().st_size
    size_kb = size_bytes / 1024.0
    errors: list[str] = []
    warnings: list[str] = []

    if max_kb is not None and size_kb > max_kb:
        errors.append(f"size {size_kb:.1f} KB exceeds --max-kb {max_kb:.1f}")

    try:
        root = ET.fromstring(raw)
    except ET.ParseError as exc:
        return False, f"FAIL {path}: invalid XML ({exc})"

    if local_name(root.tag).lower() != "svg":
        errors.append(f"root element is <{local_name(root.tag)}>, expected <svg>")

    viewbox = root.attrib.get("viewBox", "")
    if not viewbox:
        errors.append("missing viewBox attribute")
    elif not VIEWBOX_RE.match(viewbox):
        errors.append(f"invalid viewBox {viewbox!r}")
    else:
        nums = [float(tok) for tok in re.split(r"[\s,]+", viewbox.strip())]
        if len(nums) != 4 or nums[2] <= 0 or nums[3] <= 0:
            errors.append(f"viewBox width/height must be positive ({viewbox!r})")

    if DATA_IMG_RE.search(raw):
        errors.append("contains embedded data:image/ URI")

    if JS_URI_RE.search(raw):
        errors.append("contains javascript: URI")

    path_count = 0
    for elem in root.iter():
        tag = local_name(elem.tag).lower()
        if tag in {"path", "circle", "rect", "polygon", "polyline", "ellipse", "line"}:
            path_count += 1
        if tag in {"script", "foreignobject"}:
            errors.append(f"forbidden element <{tag}>")
        if tag == "image":
            errors.append("forbidden embedded <image> element")
        if not allow_text and tag in {"text", "tspan"}:
            errors.append(f"contains <{tag}> (outline glyphs to <path> or pass --allow-text)")

        for attr_name, attr_val in elem.attrib.items():
            short_attr = local_name(attr_name).lower()
            if short_attr.startswith("on"):
                errors.append(f"forbidden event handler attribute {short_attr!r}")
            if JS_URI_RE.search(attr_val):
                errors.append(f"forbidden javascript: value in {short_attr!r}")
            if not allow_external and short_attr in {"href", "src", "xlink:href"}:
                if HTTP_RE.search(attr_val):
                    errors.append(f"external reference in {short_attr!r}: {attr_val}")
            if not allow_external and HTTP_RE.search(attr_val):
                if attr_val.strip() not in ALLOWED_XMLNS and not attr_name.startswith("{http://www.w3.org/2000/xmlns/}"):
                    if short_attr not in {"href", "src", "xlink:href"}:
                        warnings.append(f"URL in {short_attr!r}: {attr_val}")

    if not allow_external:
        for match in HTTP_RE.finditer(raw):
            snippet = raw[max(0, match.start() - 16) : match.end() + 48]
            if "www.w3.org/2000/svg" in snippet or "www.w3.org/1999/xlink" in snippet:
                continue
            if "external reference" not in " ".join(errors):
                errors.append(f"external HTTP(S) reference found near {snippet.strip()!r}")
            break

    dedup_errors = list(dict.fromkeys(errors))
    meta = f"viewBox={viewbox or 'missing'} bytes={size_bytes} shapes={path_count}"
    if dedup_errors:
        return False, f"FAIL {path} ({meta}): " + "; ".join(dedup_errors)
    warn_suffix = f" [warn: {'; '.join(dict.fromkeys(warnings))}]" if warnings else ""
    return True, f"PASS {path} ({meta}){warn_suffix}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate pure-vector SVG files.")
    parser.add_argument("paths", nargs="+", help="SVG files or directories to scan")
    parser.add_argument("--allow-text", action="store_true", help="Allow <text>/<tspan> elements")
    parser.add_argument("--allow-external", action="store_true", help="Allow external http(s) references")
    parser.add_argument("--max-kb", type=float, default=None, help="Fail when file size exceeds this limit (KB)")
    args = parser.parse_args()

    files = collect_svgs(args.paths)
    if not files:
        print("No SVG files found.", file=sys.stderr)
        return 1

    ok_all = True
    for svg_path in files:
        ok, line = check_svg(svg_path, args.allow_text, args.allow_external, args.max_kb)
        print(line)
        if not ok:
            ok_all = False

    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
