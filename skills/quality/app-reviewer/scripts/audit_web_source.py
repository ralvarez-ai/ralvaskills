#!/usr/bin/env python3
"""Static source sweep and WCAG token contrast checker for web frontends.

Stdlib Python 3 only. Scans production frontend source files (excluding tests,
stories, mocks, generated files, and build outputs) and optionally evaluates
WCAG 2.2 AA text (4.5:1) and non-text UI border (3.0:1) contrast pairs on base
and raised surfaces from a CSS custom-property token sheet.

Exit codes:
  0  Completed (and no WCAG failures when --strict is set).
  1  Missing input path, or WCAG contrast failures with --strict.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

EXTENSIONS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".vue", ".svelte", ".astro"}
EXCLUDED_DIRS = {
    "stories",
    "mocks",
    "gen",
    "__tests__",
    "dist",
    "build",
    "coverage",
    "node_modules",
    ".next",
    ".tanstack",
    ".svelte-kit",
}
EXCLUDED_SUFFIXES = (
    ".test.ts",
    ".test.tsx",
    ".spec.ts",
    ".spec.tsx",
    ".stories.ts",
    ".stories.tsx",
    ".d.ts",
)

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
CLICK_TAG_RE = re.compile(r"<(div|span|li)\b")
ONCLICK_ATTR_RE = re.compile(r"(?<![\w-])on[cC]lick(?=\s*=|\s|>|/)")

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


def _replace_with_spaces(chunk: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in chunk)


def strip_css_comments(text: str) -> str:
    """Strip /* ... */ CSS comments while preserving strings and line numbers."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ('"', "'"):
            quote = ch
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(text[i:j])
            i = j
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                out.append(_replace_with_spaces(text[i:]))
                break
            out.append(_replace_with_spaces(text[i : end + 2]))
            i = end + 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def strip_source_comments(text: str) -> str:
    """Strip JSX {/* */}, block /* */, HTML <!-- -->, and // comments while preserving strings and newlines."""
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ('"', "'", "`"):
            quote = ch
            j = i + 1
            while j < n:
                if text[j] == "\\":
                    j += 2
                    continue
                if text[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(text[i:j])
            i = j
            continue
        # JSX comment {/* ... */}
        if ch == "{" and i + 2 < n and text[i + 1] == "/" and text[i + 2] == "*":
            end = text.find("*/", i + 3)
            if end != -1:
                k = end + 2
                while k < n and text[k] in " \t\r\n":
                    k += 1
                if k < n and text[k] == "}":
                    out.append(_replace_with_spaces(text[i : k + 1]))
                    i = k + 1
                    continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                out.append(_replace_with_spaces(text[i:]))
                break
            out.append(_replace_with_spaces(text[i : end + 2]))
            i = end + 2
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            end = text.find("\n", i + 2)
            if end == -1:
                out.append(_replace_with_spaces(text[i:]))
                break
            out.append(_replace_with_spaces(text[i:end]))
            i = end
            continue
        if ch == "<" and text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            if end == -1:
                out.append(_replace_with_spaces(text[i:]))
                break
            out.append(_replace_with_spaces(text[i : end + 3]))
            i = end + 3
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _split_top_level(text: str, sep: str) -> list[str]:
    """Split text by sep outside (), [], and quoted strings."""
    parts: list[str] = []
    start = 0
    paren = 0
    bracket = 0
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n:
                if text[i] == "\\":
                    i += 2
                    continue
                if text[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "(":
            paren += 1
        elif ch == ")" and paren > 0:
            paren -= 1
        elif ch == "[":
            bracket += 1
        elif ch == "]" and bracket > 0:
            bracket -= 1
        elif ch == sep and paren == 0 and bracket == 0:
            parts.append(text[start:i])
            start = i + 1
        i += 1
    parts.append(text[start:])
    return parts


def _normalize_selector(sel: str) -> str:
    return re.sub(r"\s+", " ", sel.strip())


def parse_block(css_text: str, selector: str) -> dict[str, str]:
    """Extract custom properties from blocks whose selector exactly matches `selector`."""
    cleaned = strip_css_comments(css_text)
    target = _normalize_selector(selector)
    tokens: dict[str, str] = {}
    i = 0
    n = len(cleaned)
    header_start = 0

    while i < n:
        ch = cleaned[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n:
                if cleaned[i] == "\\":
                    i += 2
                    continue
                if cleaned[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == ";" and header_start <= i:
            header_start = i + 1
            i += 1
            continue
        if ch == "{":
            raw_header = cleaned[header_start:i]
            # Find matching closing brace (respecting strings)
            depth = 1
            j = i + 1
            while j < n and depth > 0:
                cj = cleaned[j]
                if cj in ('"', "'"):
                    q = cj
                    j += 1
                    while j < n:
                        if cleaned[j] == "\\":
                            j += 2
                            continue
                        if cleaned[j] == q:
                            j += 1
                            break
                        j += 1
                    continue
                if cj == "{":
                    depth += 1
                elif cj == "}":
                    depth -= 1
                j += 1
            body = cleaned[i + 1 : j - 1] if depth == 0 else cleaned[i + 1 :]
            candidates = [_normalize_selector(s) for s in _split_top_level(raw_header, ",")]
            if target in candidates:
                for decl in _split_top_level(body, ";"):
                    if "{" in decl or "}" in decl:
                        continue
                    match = re.match(r"^\s*(--[A-Za-z0-9_-]+)\s*:\s*(.+?)\s*$", decl, re.DOTALL)
                    if match:
                        tokens[match.group(1)] = match.group(2).strip()
            i = j
            header_start = j
            continue
        i += 1
    return tokens


def _parse_var_call(value: str) -> tuple[str, str | None] | None:
    stripped = value.strip()
    if not stripped.startswith("var("):
        return None
    depth = 0
    end_idx = -1
    for idx, ch in enumerate(stripped):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                end_idx = idx
                break
    if end_idx != len(stripped) - 1:
        return None
    inner = stripped[4:end_idx]
    parts = _split_top_level(inner, ",")
    name = parts[0].strip()
    if not re.fullmatch(r"--[A-Za-z0-9_-]+", name):
        return None
    fallback = ",".join(parts[1:]).strip() if len(parts) > 1 else None
    return (name, fallback)


def resolve_token(tokens: dict[str, str], name: str, _seen: frozenset[str] = frozenset()) -> str | None:
    if name in _seen or len(_seen) >= 12:
        return None
    value = tokens.get(name)
    if value is None:
        return None
    return _resolve_value(tokens, value, _seen | {name})


def _resolve_value(tokens: dict[str, str], value: str, seen: frozenset[str]) -> str | None:
    parsed = _parse_var_call(value)
    if parsed is None:
        return value.strip()
    ref_name, fallback = parsed
    resolved = resolve_token(tokens, ref_name, seen)
    if resolved is not None:
        return resolved
    if fallback is not None and fallback != "":
        return _resolve_value(tokens, fallback, seen | {ref_name})
    return None


def _parse_alpha(raw: str) -> float | None:
    s = raw.strip()
    if s.endswith("%"):
        try:
            return float(s[:-1]) / 100.0
        except ValueError:
            return None
    try:
        return float(s)
    except ValueError:
        return None


def _parse_angle_deg(raw: str) -> float | None:
    s = raw.strip().lower()
    if s == "none":
        return 0.0
    try:
        if s.endswith("deg"):
            return float(s[:-3])
        if s.endswith("rad"):
            return math.degrees(float(s[:-3]))
        if s.endswith("grad"):
            return float(s[:-4]) * 0.9
        if s.endswith("turn"):
            return float(s[:-4]) * 360.0
        return float(s)
    except ValueError:
        return None


def _parse_rgb_channel(raw: str) -> int | None:
    s = raw.strip()
    if s == "none":
        return 0
    try:
        if s.endswith("%"):
            val = float(s[:-1]) / 100.0 * 255.0
        else:
            val = float(s)
        return max(0, min(255, round(val)))
    except ValueError:
        return None


def _linear_to_srgb_byte(c: float) -> int:
    clamped = max(0.0, min(1.0, c))
    if clamped <= 0.0031308:
        srgb = 12.92 * clamped
    else:
        srgb = 1.055 * (clamped ** (1.0 / 2.4)) - 0.055
    return max(0, min(255, round(srgb * 255.0)))


def _hsl_to_rgb(h_deg: float, s: float, l: float) -> tuple[int, int, int]:
    h = (h_deg % 360.0) / 360.0
    s = max(0.0, min(1.0, s))
    l = max(0.0, min(1.0, l))
    if s == 0.0:
        v = round(l * 255.0)
        return (v, v, v)
    q = l * (1.0 + s) if l < 0.5 else l + s - l * s
    p = 2.0 * l - q

    def hue_to_rgb(t: float) -> float:
        t %= 1.0
        if t < 1.0 / 6.0:
            return p + (q - p) * 6.0 * t
        if t < 0.5:
            return q
        if t < 2.0 / 3.0:
            return p + (q - p) * (2.0 / 3.0 - t) * 6.0
        return p

    return (
        round(hue_to_rgb(h + 1.0 / 3.0) * 255.0),
        round(hue_to_rgb(h) * 255.0),
        round(hue_to_rgb(h - 1.0 / 3.0) * 255.0),
    )


def _oklch_to_rgb(l_val: float, c_val: float, h_deg: float) -> tuple[int, int, int]:
    h_rad = math.radians(h_deg)
    a = c_val * math.cos(h_rad)
    b = c_val * math.sin(h_rad)
    l_ = l_val + 0.3963377774 * a + 0.2158037573 * b
    m_ = l_val - 0.1055613458 * a - 0.0638541728 * b
    s_ = l_val - 0.0894841775 * a - 1.2914855480 * b
    l3 = l_ * l_ * l_
    m3 = m_ * m_ * m_
    s3 = s_ * s_ * s_
    r = +4.0767416621 * l3 - 3.3077115913 * m3 + 0.2309699292 * s3
    g = -1.2684380046 * l3 + 2.6097574011 * m3 - 0.3413193965 * s3
    bl = -0.0041960863 * l3 - 0.7034186147 * m3 + 1.7076147010 * s3
    return (_linear_to_srgb_byte(r), _linear_to_srgb_byte(g), _linear_to_srgb_byte(bl))


def parse_color(value: str | None) -> tuple[tuple[int, int, int] | None, str | None]:
    """Parse an opaque CSS color into an sRGB (r, g, b) tuple, or return (None, reason)."""
    if not value:
        return (None, "missing token value")
    raw = value.strip()

    match_6 = re.fullmatch(r"#([0-9a-fA-F]{6})", raw)
    if match_6:
        num = int(match_6.group(1), 16)
        return (((num >> 16) & 255, (num >> 8) & 255, num & 255), None)

    match_3 = re.fullmatch(r"#([0-9a-fA-F]{3})", raw)
    if match_3:
        d = match_3.group(1)
        return ((int(d[0] * 2, 16), int(d[1] * 2, 16), int(d[2] * 2, 16)), None)

    match_8 = re.fullmatch(r"#([0-9a-fA-F]{8})", raw)
    if match_8:
        h = match_8.group(1)
        alpha = int(h[6:8], 16) / 255.0
        if alpha < 1.0:
            return (None, f"translucent 8-digit hex color ({raw})")
        return ((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)), None)

    match_4 = re.fullmatch(r"#([0-9a-fA-F]{4})", raw)
    if match_4:
        d = match_4.group(1)
        alpha = int(d[3] * 2, 16) / 255.0
        if alpha < 1.0:
            return (None, f"translucent 4-digit hex color ({raw})")
        return ((int(d[0] * 2, 16), int(d[1] * 2, 16), int(d[2] * 2, 16)), None)

    fn_match = re.fullmatch(r"(rgba?|hsla?|oklch)\s*\(([^()]+)\)", raw, re.IGNORECASE)
    if not fn_match:
        return (None, f"unsupported color format ({raw})")

    fn = fn_match.group(1).lower()
    args_str = fn_match.group(2).strip()
    alpha_str: str | None = None
    if "/" in args_str:
        color_part, alpha_str = args_str.split("/", 1)
        parts = [p for p in re.split(r"[\s,]+", color_part.strip()) if p]
    elif "," in args_str:
        parts = [p.strip() for p in args_str.split(",")]
        if len(parts) == 4:
            alpha_str = parts[3]
            parts = parts[:3]
    else:
        parts = [p for p in args_str.split() if p]

    if alpha_str is not None:
        alpha = _parse_alpha(alpha_str)
        if alpha is None:
            return (None, f"invalid alpha in color ({raw})")
        if alpha < 1.0:
            return (None, f"translucent color ({raw})")

    if len(parts) != 3:
        return (None, f"unsupported {fn}() syntax ({raw})")

    if fn in ("rgb", "rgba"):
        r = _parse_rgb_channel(parts[0])
        g = _parse_rgb_channel(parts[1])
        b = _parse_rgb_channel(parts[2])
        if r is None or g is None or b is None:
            return (None, f"invalid rgb() channel ({raw})")
        return ((r, g, b), None)

    if fn in ("hsl", "hsla"):
        h = _parse_angle_deg(parts[0])
        if h is None or not (parts[1].endswith("%") or parts[1] == "none") or not (parts[2].endswith("%") or parts[2] == "none"):
            return (None, f"invalid hsl() syntax ({raw})")
        try:
            s = 0.0 if parts[1] == "none" else float(parts[1][:-1]) / 100.0
            l = 0.0 if parts[2] == "none" else float(parts[2][:-1]) / 100.0
        except ValueError:
            return (None, f"invalid hsl() value ({raw})")
        return (_hsl_to_rgb(h, s, l), None)

    if fn == "oklch":
        try:
            l_raw = parts[0].strip()
            c_raw = parts[1].strip()
            l_val = 0.0 if l_raw == "none" else (float(l_raw[:-1]) / 100.0 if l_raw.endswith("%") else float(l_raw))
            c_val = 0.0 if c_raw == "none" else (float(c_raw[:-1]) / 100.0 * 0.4 if c_raw.endswith("%") else float(c_raw))
        except ValueError:
            return (None, f"invalid oklch() value ({raw})")
        h = _parse_angle_deg(parts[2])
        if h is None:
            return (None, f"invalid oklch() hue ({raw})")
        return (_oklch_to_rgb(l_val, c_val, h), None)

    return (None, f"unsupported color format ({raw})")


def hex_to_rgb(value: str | None) -> tuple[int, int, int] | None:
    rgb, _ = parse_color(value)
    return rgb


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    weights = (0.2126, 0.7152, 0.0722)
    total = 0.0
    for channel, weight in zip(rgb, weights):
        srgb = channel / 255.0
        lin = srgb / 12.92 if srgb <= 0.04045 else ((srgb + 0.055) / 1.055) ** 2.4
        total += lin * weight
    return total


def contrast_ratio(fg: str | None, bg: str | None) -> float | None:
    rgb_fg, _ = parse_color(fg)
    rgb_bg, _ = parse_color(bg)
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
    skipped: list[dict[str, object]] = []
    checked = 0
    for theme_name, theme_tokens in themes:
        for label, fg_key, bg_key, minimum in DEFAULT_CONTRAST_PAIRS:
            if fg_key not in theme_tokens or bg_key not in theme_tokens:
                continue
            fg = resolve_token(theme_tokens, fg_key)
            bg = resolve_token(theme_tokens, bg_key)
            rgb_fg, fg_err = parse_color(fg)
            rgb_bg, bg_err = parse_color(bg)
            if rgb_fg is None or rgb_bg is None:
                reasons = []
                if fg_err:
                    reasons.append(f"{fg_key}: {fg_err}")
                if bg_err:
                    reasons.append(f"{bg_key}: {bg_err}")
                skipped.append(
                    {
                        "theme": theme_name,
                        "pair": label,
                        "fg_token": fg_key,
                        "fg": fg,
                        "bg_token": bg_key,
                        "bg": bg,
                        "reason": "; ".join(reasons),
                    }
                )
                continue
            l1 = relative_luminance(rgb_fg)
            l2 = relative_luminance(rgb_bg)
            ratio = (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)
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
        "skipped": skipped,
    }


def find_clickable_static_tags(text: str) -> list[tuple[str, int]]:
    """Find <div|span|li ...> opening tags with an onClick/onclick attribute, respecting JSX braces and quotes."""
    hits: list[tuple[str, int]] = []
    n = len(text)
    for match in CLICK_TAG_RE.finditer(text):
        tag = match.group(1)
        pos = match.end()
        brace_depth = 0
        attr_buf: list[str] = []
        while pos < n:
            ch = text[pos]
            if ch in ('"', "'", "`"):
                quote = ch
                pos += 1
                while pos < n:
                    if text[pos] == "\\":
                        pos += 2
                        continue
                    if text[pos] == quote:
                        pos += 1
                        break
                    pos += 1
                if brace_depth == 0:
                    attr_buf.append(" ")
                continue
            if ch == "{":
                brace_depth += 1
                pos += 1
                continue
            if ch == "}":
                if brace_depth > 0:
                    brace_depth -= 1
                pos += 1
                continue
            if ch == ">" and brace_depth == 0:
                attr_buf.append(">")
                break
            if brace_depth == 0:
                attr_buf.append(ch)
            pos += 1
        attr_text = "".join(attr_buf)
        if ONCLICK_ATTR_RE.search(attr_text):
            hits.append((tag, match.start()))
    return hits


def sweep_source(src_root: Path, max_lines: int) -> dict[str, object]:
    counts = {key: 0 for key in PATTERNS}
    counts["div_onclick"] = 0
    counts["span_li_onclick"] = 0
    samples: dict[str, list[str]] = {key: [] for key in PATTERNS}
    samples["div_onclick"] = []
    samples["span_li_onclick"] = []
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
            raw_text = path.read_text(encoding="utf-8", errors="ignore")
            raw_lines = raw_text.splitlines()
            if len(raw_lines) > max_lines:
                large_files.append({"file": rel, "lines": len(raw_lines)})

            cleaned_text = strip_source_comments(raw_text)
            for tag, start_pos in find_clickable_static_tags(cleaned_text):
                bucket = "div_onclick" if tag == "div" else "span_li_onclick"
                counts[bucket] += 1
                if len(samples[bucket]) < 10:
                    lineno = cleaned_text.count("\n", 0, start_pos) + 1
                    samples[bucket].append(f"{rel}:{lineno}")

            in_ui = is_ui_primitive(path, src_root)
            for lineno, line in enumerate(cleaned_text.splitlines(), start=1):
                if not line.strip():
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
        skipped = contrast.get("skipped", [])
        assert isinstance(skipped, list)
        for item in skipped:
            out.append(f"  WARN SKIP [{item['theme']}] {item['pair']}: {item['reason']}")
    return "\n".join(out)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Static web UI sweep and WCAG contrast checker.")
    parser.add_argument("src_dir", type=Path, help="Path to frontend source directory (e.g. web/src)")
    parser.add_argument("--tokens", type=Path, default=None, help="Path to CSS token sheet")
    parser.add_argument("--base-selector", default="@theme static", help="CSS block header for base theme")
    parser.add_argument("--light-selector", default=':root[data-theme="light"]', help="CSS block header for light theme")
    parser.add_argument("--max-lines", type=int, default=300, help="Line count threshold for large-file report")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when any WCAG contrast pair fails")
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

    if args.strict and contrast is not None and contrast["failures"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
