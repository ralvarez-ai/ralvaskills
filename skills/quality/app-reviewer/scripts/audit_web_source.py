#!/usr/bin/env python3
"""Static source sweep and WCAG token contrast checker for web frontends.

Stdlib Python 3 only. Scans production frontend source files (excluding tests,
stories, mocks, generated files, and build outputs) and optionally evaluates
WCAG 2.2 AA text (4.5:1) and non-text UI border (3.0:1) contrast pairs on base
and raised surfaces from a CSS custom-property token sheet.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".vue", ".svelte"}
EXCLUDED_DIRS = {"stories", "mocks", "gen", "__tests__", "dist", "node_modules", ".next", ".tanstack"}
EXCLUDED_SUFFIXES = (".test.ts", ".test.tsx", ".spec.ts", ".spec.tsx", ".stories.ts", ".stories.tsx", ".d.ts")

PATTERNS: dict[str, re.Pattern[str]] = {
    "hex_literal": re.compile(r"(?<![&\w])#[0-9a-fA-F]{3,8}\b"),
    "rgb_literal": re.compile(r"\brgba?\s*\("),
    "tailwind_palette": re.compile(
        r"\b(?:bg|text|border|ring|from|to|via)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-[0-9]{2,3}\b"
    ),
    "transition_all": re.compile(r"\btransition-all\b|transition\s*:\s*all\b"),
    "outline_none": re.compile(r"\boutline-none\b|outline\s*:\s*none\b"),
    "space_y": re.compile(r"\bspace-y-(?:[0-9.]+|\[[^\]]+\]|px)\b"),
    "arbitrary_numeric_bracket": re.compile(r"-\[[0-9]+(?:\.[0-9]+)?(?:px|rem|em|vh|vw|dvh)\]"),
    "overflow_hidden": re.compile(r"\boverflow-hidden\b"),
    "sticky": re.compile(r"\bsticky\b"),
    "vh_height": re.compile(r"\bmin-h-screen\b|\bh-screen\b|\b100vh\b"),
}

RAW_HTML_TAGS = ("button", "input", "select", "textarea", "table", "dialog")
RAW_HTML_PATTERNS = {tag: re.compile(rf"<{tag}\b") for tag in RAW_HTML_TAGS}

DEFAULT_CONTRAST_PAIRS: list[tuple[str, str, str, float]] = [
    ("text/bg", "--color-text", "--color-bg", 4.5),
    ("text/card", "--color-text", "--color-card", 4.5),
    ("muted/bg", "--color-muted", "--color-bg", 4.5),
    ("muted/elevated", "--color-muted", "--color-elevated", 4.5),
    ("faint/bg", "--color-faint", "--color-bg", 4.5),
    ("faint/card", "--color-faint", "--color-card", 4.5),
    ("faint/elevated", "--color-faint", "--color-elevated", 4.5),
    ("accent-text/bg", "--color-accent-text", "--color-bg", 4.5),
    ("accent-text/card", "--color-accent-text", "--color-card", 4.5),
    ("accent-text/accent-tint", "--color-accent-text", "--color-accent-tint", 4.5),
    ("on-accent/accent", "--color-on-accent", "--color-accent", 4.5),
    ("on-accent/accent-solid", "--color-on-accent", "--color-accent-solid", 4.5),
    ("danger-text/danger-soft", "--color-danger-text", "--color-danger-soft", 4.5),
    ("warning-text/warn-soft", "--color-warning-text", "--color-warn-soft", 4.5),
    ("success-text/success-soft", "--color-success-text", "--color-success-soft", 4.5),
    ("info/info-soft", "--color-info", "--color-info-soft", 4.5),
    ("border-strong/bg", "--color-border-strong", "--color-bg", 3.0),
    ("border-strong/card", "--color-border-strong", "--color-card", 3.0),
    ("border-strong/elevated", "--color-border-strong", "--color-elevated", 3.0),
    ("border-strong/field", "--color-border-strong", "--color-field", 3.0),
    ("sidebar-label/sidebar", "--color-sidebar-label", "--color-sidebar", 4.5),
    ("sidebar-fg/sidebar-active", "--color-sidebar-fg", "--color-sidebar-active", 4.5),
]


def is_excluded(path: Path, root: Path) -> bool:
    rel_parts = path.relative_to(root).parts
    if any(part in EXCLUDED_DIRS for part in rel_parts[:-1]):
        return True
    if path.suffix not in EXTENSIONS:
        return True
    name = path.name
    if any(name.endswith(suffix) for suffix in EXCLUDED_SUFFIXES):
        return True
    return False


def is_ui_primitive(path: Path, root: Path) -> bool:
    parts = [p.lower() for p in path.relative_to(root).parts]
    for idx in range(len(parts) - 1):
        if parts[idx] == "components" and parts[idx + 1] == "ui":
            return True
    return False


def parse_block(css_text: str, selector: str) -> dict[str, str]:
    idx = css_text.find(selector)
    if idx == -1:
        return {}
    open_brace = css_text.find("{", idx)
    if open_brace == -1:
        return {}
    depth = 0
    end_brace = open_brace
    for pos in range(open_brace, len(css_text)):
        ch = css_text[pos]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end_brace = pos
                break
    body = css_text[open_brace + 1 : end_brace]
    tokens: dict[str, str] = {}
    for line in body.splitlines():
        match = re.match(r"^\s*(--[a-z0-9-]+)\s*:\s*([^;]+);", line)
        if match:
            tokens[match.group(1)] = match.group(2).strip()
    return tokens


def resolve_token(tokens: dict[str, str], name: str) -> str | None:
    value = tokens.get(name)
    for _ in range(6):
        if not value or not value.startswith("var("):
            break
        inner = value[4:-1].split(",")[0].strip()
        value = tokens.get(inner)
    return value


def hex_to_rgb(value: str | None) -> tuple[int, int, int] | None:
    if not value:
        return None
    raw = value.strip()
    match_long = re.fullmatch(r"#([0-9a-fA-F]{6})", raw)
    if match_long:
        num = int(match_long.group(1), 16)
        return ((num >> 16) & 255, (num >> 8) & 255, num & 255)
    match_short = re.fullmatch(r"#([0-9a-fA-F]{3})", raw)
    if match_short:
        digits = match_short.group(1)
        return (int(digits[0] * 2, 16), int(digits[1] * 2, 16), int(digits[2] * 2, 16))
    return None


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    weights = (0.2126, 0.7152, 0.0722)
    total = 0.0
    for channel, weight in zip(rgb, weights):
        srgb = channel / 255.0
        lin = srgb / 12.92 if srgb <= 0.03928 else ((srgb + 0.055) / 1.055) ** 2.4
        total += lin * weight
    return total


def contrast_ratio(fg: str | None, bg: str | None) -> float | None:
    rgb_fg = hex_to_rgb(fg)
    rgb_bg = hex_to_rgb(bg)
    if rgb_fg is None or rgb_bg is None:
        return None
    l1 = relative_luminance(rgb_fg)
    l2 = relative_luminance(rgb_bg)
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def check_tokens(tokens_path: Path, base_selector: str, light_selector: str) -> dict[str, object]:
    css_text = tokens_path.read_text(encoding="utf-8")
    base = parse_block(css_text, base_selector)
    if not base and base_selector != ":root":
        base = parse_block(css_text, ":root")
    light_override = parse_block(css_text, light_selector)
    themes: list[tuple[str, dict[str, str]]] = [("base", base)]
    if light_override:
        merged = dict(base)
        merged.update(light_override)
        themes.append(("light", merged))

    failures: list[dict[str, object]] = []
    checked = 0
    for theme_name, theme_tokens in themes:
        for label, fg_key, bg_key, minimum in DEFAULT_CONTRAST_PAIRS:
            fg = resolve_token(theme_tokens, fg_key)
            bg = resolve_token(theme_tokens, bg_key)
            ratio = contrast_ratio(fg, bg)
            if ratio is None:
                continue
            checked += 1
            if ratio < minimum:
                failures.append(
                    {
                        "theme": theme_name,
                        "pair": label,
                        "fg_token": fg_key,
                        "fg": fg,
                        "bg_token": bg_key,
                        "bg": bg,
                        "ratio": round(ratio, 2),
                        "min": minimum,
                    }
                )
    return {
        "tokens_file": str(tokens_path),
        "base_count": len(base),
        "light_override_count": len(light_override),
        "checked_pairs": checked,
        "failures": failures,
    }


def sweep_source(src_root: Path, max_lines: int) -> dict[str, object]:
    counts = {key: 0 for key in PATTERNS}
    counts["div_onclick"] = 0
    samples: dict[str, list[str]] = {key: [] for key in PATTERNS}
    samples["div_onclick"] = []
    div_onclick_re = re.compile(r"<div\b[^>]*\bonClick\b", re.DOTALL)
    raw_html_counts = {tag: 0 for tag in RAW_HTML_TAGS}
    raw_html_samples: dict[str, list[str]] = {tag: [] for tag in RAW_HTML_TAGS}
    large_files: list[dict[str, object]] = []
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(src_root):
        dirnames[:] = [d for d in sorted(dirnames) if d not in EXCLUDED_DIRS]
        for filename in sorted(filenames):
            path = Path(dirpath) / filename
            if is_excluded(path, src_root):
                continue
            file_count += 1
            rel = str(path.relative_to(src_root))
            text = path.read_text(encoding="utf-8", errors="ignore")
            lines = text.splitlines()
            if len(lines) > max_lines:
                large_files.append({"file": rel, "lines": len(lines)})
            for match in div_onclick_re.finditer(text):
                counts["div_onclick"] += 1
                if len(samples["div_onclick"]) < 10:
                    lineno = text.count("\n", 0, match.start()) + 1
                    samples["div_onclick"].append(f"{rel}:{lineno}")
            in_ui = is_ui_primitive(path, src_root)
            for lineno, line in enumerate(lines, start=1):
                stripped = line.lstrip()
                if stripped.startswith("//") or stripped.startswith("*"):
                    continue
                for key, pattern in PATTERNS.items():
                    matches = pattern.findall(line)
                    if matches:
                        counts[key] += len(matches)
                        if len(samples[key]) < 10:
                            samples[key].append(f"{rel}:{lineno}")
                if not in_ui:
                    for tag, pattern in RAW_HTML_PATTERNS.items():
                        matches = pattern.findall(line)
                        if matches:
                            raw_html_counts[tag] += len(matches)
                            if len(raw_html_samples[tag]) < 8:
                                raw_html_samples[tag].append(f"{rel}:{lineno}")

    large_files.sort(key=lambda item: int(item["lines"]), reverse=True)
    return {
        "source_root": str(src_root),
        "production_files": file_count,
        "pattern_counts": counts,
        "pattern_samples": samples,
        "raw_html_outside_ui": raw_html_counts,
        "raw_html_samples": raw_html_samples,
        "files_over_limit": large_files,
        "line_limit": max_lines,
    }


def render_text(sweep: dict[str, object], contrast: dict[str, object] | None) -> str:
    out: list[str] = [
        f"Source root: {sweep['source_root']}",
        f"Production files scanned: {sweep['production_files']}",
        "",
        "Static sweep counts:",
    ]
    counts = sweep["pattern_counts"]
    assert isinstance(counts, dict)
    for key, value in counts.items():
        out.append(f"  {key}: {value}")
    raw_counts = sweep["raw_html_outside_ui"]
    assert isinstance(raw_counts, dict)
    out.append("")
    out.append("Raw HTML controls outside components/ui/:")
    for tag, value in raw_counts.items():
        out.append(f"  <{tag}>: {value}")
    large = sweep["files_over_limit"]
    assert isinstance(large, list)
    out.append("")
    out.append(f"Files over {sweep['line_limit']} lines ({len(large)}):")
    for item in large[:15]:
        out.append(f"  {item['file']}: {item['lines']}")
    if contrast is not None:
        out.append("")
        out.append(f"Token contrast ({contrast['tokens_file']}):")
        out.append(
            f"  base tokens: {contrast['base_count']}, light overrides: {contrast['light_override_count']}, pairs checked: {contrast['checked_pairs']}"
        )
        failures = contrast["failures"]
        assert isinstance(failures, list)
        if not failures:
            out.append("  PASS: no contrast failures in checked pairs")
        else:
            for item in failures:
                out.append(
                    f"  FAIL [{item['theme']}] {item['pair']}: {item['fg']} on {item['bg']} = {item['ratio']}:1 (min {item['min']}:1)"
                )
    return "\n".join(out)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Static web UI sweep and WCAG contrast checker.")
    parser.add_argument("src_dir", type=Path, help="Path to frontend source directory (e.g. web/src)")
    parser.add_argument("--tokens", type=Path, default=None, help="Path to CSS token sheet")
    parser.add_argument("--base-selector", default="@theme static", help="CSS block header for base theme")
    parser.add_argument("--light-selector", default=':root[data-theme="light"]', help="CSS block header for light theme")
    parser.add_argument("--max-lines", type=int, default=300, help="Line count threshold for large-file report")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    if not args.src_dir.is_dir():
        print(f"source directory not found: {args.src_dir}", file=sys.stderr)
        return 1

    sweep = sweep_source(args.src_dir, args.max_lines)
    contrast: dict[str, object] | None = None
    if args.tokens is not None:
        if not args.tokens.is_file():
            print(f"tokens file not found: {args.tokens}", file=sys.stderr)
            return 1
        contrast = check_tokens(args.tokens, args.base_selector, args.light_selector)

    if args.json:
        payload: dict[str, object] = {"sweep": sweep}
        if contrast is not None:
            payload["contrast"] = contrast
        print(json.dumps(payload, indent=2))
    else:
        print(render_text(sweep, contrast))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
