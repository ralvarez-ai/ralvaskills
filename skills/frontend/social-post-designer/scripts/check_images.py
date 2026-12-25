#!/usr/bin/env python3
"""Check image format, JPEG component count, and optional dimensions or aspect ratio.

Usage:
  python3 check_images.py [--format jpeg|png] [--expect WxH] [--ratio W:H] [--json] FILES...

Supports PNG and JPEG headers without third-party dependencies. Rejects non-3-component JPEGs
(such as CMYK/YCCK or grayscale); ICC profiles are not parsed, so verify sRGB at export time.
Exits 1 on any mismatch.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

JPEG_SOF = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def read_png(data: bytes) -> tuple[int, int]:
    if not data.startswith(b"\x89PNG\r\n\x1a\n") or len(data) < 24:
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def read_jpeg(data: bytes) -> tuple[int, int, int]:
    if not data.startswith(b"\xff\xd8"):
        raise ValueError("not a JPEG file")
    index = 2
    length = len(data)
    while index < length:
        if data[index] != 0xFF:
            index += 1
            continue
        while index < length and data[index] == 0xFF:
            index += 1
        if index >= length:
            break
        marker = data[index]
        index += 1
        if marker == 0x00:
            continue
        if marker in (0xD9, 0xDA):
            break
        if marker in (0x01, 0xD8) or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > length:
            break
        segment_length = struct.unpack(">H", data[index : index + 2])[0]
        if segment_length < 2:
            break
        if marker in JPEG_SOF:
            if index + 8 > length or segment_length < 8:
                break
            height, width = struct.unpack(">HH", data[index + 3 : index + 7])
            components = data[index + 7]
            if width == 0 or height == 0:
                raise ValueError("invalid JPEG dimensions")
            return width, height, components
        index += segment_length
    raise ValueError("JPEG dimensions not found")


def inspect(path: Path) -> dict:
    data = path.read_bytes()
    if data.startswith(b"\x89PNG"):
        width, height = read_png(data)
        return {"path": str(path), "format": "png", "width": width, "height": height}
    if data.startswith(b"\xff\xd8"):
        width, height, components = read_jpeg(data)
        return {
            "path": str(path),
            "format": "jpeg",
            "width": width,
            "height": height,
            "components": components,
        }
    raise ValueError("unsupported image format (expected PNG or JPEG)")


def parse_size(value: str) -> tuple[int, int]:
    parts = value.lower().split("x")
    if len(parts) != 2 or not all(part.isdigit() and int(part) > 0 for part in parts):
        raise argparse.ArgumentTypeError("expected WxH, for example 1080x1350")
    return int(parts[0]), int(parts[1])


def parse_ratio(value: str) -> tuple[int, int]:
    parts = value.split(":")
    if len(parts) != 2 or not all(part.isdigit() and int(part) > 0 for part in parts):
        raise argparse.ArgumentTypeError("expected W:H, for example 4:5")
    return int(parts[0]), int(parts[1])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--format", choices=("jpeg", "png"), help="required image format")
    parser.add_argument("--expect", type=parse_size, metavar="WxH", help="required exact size")
    parser.add_argument("--ratio", type=parse_ratio, metavar="W:H", help="required aspect ratio")
    parser.add_argument("--json", action="store_true", help="emit JSON results")
    args = parser.parse_args()

    results = []
    failed = False
    for path in args.files:
        try:
            item = inspect(path)
        except (OSError, ValueError) as error:
            failed = True
            results.append({"path": str(path), "error": str(error)})
            continue
        width, height = item["width"], item["height"]
        problems = []
        if args.format and item["format"] != args.format:
            problems.append(f"format is {item['format']}, expected {args.format}")
        if item["format"] == "jpeg" and item["components"] != 3:
            if item["components"] == 4:
                problems.append("JPEG has 4 components (CMYK/YCCK), expected 3 (sRGB)")
            elif item["components"] == 1:
                problems.append("JPEG has 1 component (grayscale), expected 3 (sRGB)")
            else:
                problems.append(f"JPEG has {item['components']} components, expected 3 (sRGB)")
        if args.expect and (width, height) != args.expect:
            problems.append(f"size is {width}x{height}, expected {args.expect[0]}x{args.expect[1]}")
        if args.ratio:
            rw, rh = args.ratio
            if abs(width * rh - height * rw) > height * rw * 0.01:
                problems.append(f"ratio is {width}:{height}, expected {rw}:{rh}")
        item["problems"] = problems
        item["pass"] = not problems
        failed = failed or bool(problems)
        results.append(item)

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            if "error" in item:
                print(f"FAIL {item['path']}: {item['error']}")
                continue
            status = "PASS" if item["pass"] else "FAIL"
            suffix = "" if item["pass"] else " - " + "; ".join(item["problems"])
            print(f"{status} {item['path']} {item['format']} {item['width']}x{item['height']}{suffix}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
