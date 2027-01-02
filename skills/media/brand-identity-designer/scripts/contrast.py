#!/usr/bin/env python3
"""Check WCAG 2.2 contrast ratios for colour pairs.

Usage:
  python3 contrast.py FG BG [--large]
  python3 contrast.py --pair FG:BG[:large|:ui] [--pair ...] [--json]

FG and BG accept #rgb, #rrggbb or rgb(r, g, b). Exits 1 if any pair misses its threshold.
"""

from __future__ import annotations

import argparse
import json
import re
import sys


def parse_color(value: str) -> tuple[int, int, int]:
    text = value.strip().lower()
    if text.startswith("#"):
        digits = text[1:]
        if len(digits) == 3:
            digits = "".join(ch * 2 for ch in digits)
        if len(digits) == 6 and re.fullmatch(r"[0-9a-f]{6}", digits):
            return tuple(int(digits[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    match = re.fullmatch(r"rgb\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*\)", text)
    if match:
        rgb = tuple(int(part) for part in match.groups())
        if all(0 <= channel <= 255 for channel in rgb):
            return rgb  # type: ignore[return-value]
    raise ValueError(f"unsupported colour: {value!r}")


def channel(value: int) -> float:
    srgb = value / 255.0
    return srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4


def luminance(rgb: tuple[int, int, int]) -> float:
    red, green, blue = (channel(c) for c in rgb)
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(fg: tuple[int, int, int], bg: tuple[int, int, int]) -> float:
    high, low = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def threshold_for(kind: str) -> float:
    return 3.0 if kind in {"large", "ui"} else 4.5


def parse_pair(value: str) -> tuple[str, str, str]:
    parts = value.split(":")
    if len(parts) not in (2, 3):
        raise argparse.ArgumentTypeError("pair must be FG:BG or FG:BG:large|ui")
    kind = parts[2].lower() if len(parts) == 3 else "normal"
    if kind not in {"normal", "large", "ui"}:
        raise argparse.ArgumentTypeError("pair kind must be normal, large or ui")
    return parts[0], parts[1], kind


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fg", nargs="?", help="foreground colour")
    parser.add_argument("bg", nargs="?", help="background colour")
    parser.add_argument("--large", action="store_true", help="use the 3:1 large-text threshold")
    parser.add_argument("--pair", action="append", type=parse_pair, default=[], metavar="FG:BG[:large|ui]")
    parser.add_argument("--json", action="store_true", help="emit JSON results")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    pairs = list(args.pair)
    if args.fg and args.bg:
        pairs.append((args.fg, args.bg, "large" if args.large else "normal"))
    if not pairs:
        parser.error("provide FG BG or at least one --pair")

    results = []
    failed = False
    for fg_text, bg_text, kind in pairs:
        try:
            fg = parse_color(fg_text)
            bg = parse_color(bg_text)
        except ValueError as error:
            parser.error(str(error))
        ratio = contrast_ratio(fg, bg)
        need = threshold_for(kind)
        passed = ratio >= need
        failed = failed or not passed
        results.append(
            {
                "fg": fg_text,
                "bg": bg_text,
                "kind": kind,
                "ratio": round(ratio, 2),
                "threshold": need,
                "pass": passed,
            }
        )

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            verdict = "PASS" if item["pass"] else "FAIL"
            print(
                f"{verdict} {item['fg']} on {item['bg']} "
                f"({item['kind']}): {item['ratio']:.2f}:1, needs {item['threshold']:.1f}:1"
            )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
