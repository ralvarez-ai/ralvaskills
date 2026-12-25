#!/usr/bin/env python3
"""Stdlib SVG quality and security checker for pure-vector masters."""

from __future__ import annotations

import argparse
import io
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

VIEWBOX_RE = re.compile(r"^\s*(-?\d*\.?\d+(?:[eE][+-]?\d+)?[\s,]+){3}(-?\d*\.?\d+(?:[eE][+-]?\d+)?)\s*$")
HTTP_RE = re.compile(r"https?://", re.IGNORECASE)
DANGEROUS_SCHEME_RE = re.compile(r"(?<![a-z0-9+.-])(javascript|vbscript|data|file|blob):", re.IGNORECASE)
CTRL_WS_RE = re.compile(r"[\x00-\x20\x7f]+")
COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
CSS_ESCAPE_RE = re.compile(r"\\([0-9a-fA-F]{1,6})\s?")
CSS_AT_BANNED_RE = re.compile(r"@\s*(import|font-face)\b", re.IGNORECASE)
CSS_URL_RE = re.compile(r"url\(\s*([^)]*?)\s*\)", re.IGNORECASE)
DTD_RE = re.compile(r"<!\s*(DOCTYPE|ENTITY)\b", re.IGNORECASE)
PI_RE = re.compile(r"<\?([A-Za-z_][\w:.-]*)")
ALLOWED_XMLNS = {
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/1999/xlink",
    "http://www.w3.org/XML/1998/namespace",
}
XML_NS = "http://www.w3.org/XML/1998/namespace"
FORBIDDEN_TAGS = {
    "script",
    "foreignobject",
    "image",
    "animate",
    "animatemotion",
    "animatetransform",
    "set",
    "iframe",
    "embed",
    "object",
    "link",
}
REF_ATTRS = {
    "href",
    "src",
    "action",
    "formaction",
    "data",
    "poster",
    "longdesc",
    "dynsrc",
    "lowsrc",
}


def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def normalize_for_scheme(value: str) -> str:
    return CTRL_WS_RE.sub("", value).lower()


def decode_css(css: str) -> str:
    no_comments = CSS_COMMENT_RE.sub("", css)

    def _unescape(match: re.Match[str]) -> str:
        code = int(match.group(1), 16)
        if 0 < code <= 0x10FFFF:
            return chr(code)
        return ""

    return CSS_ESCAPE_RE.sub(_unescape, no_comments)


def check_css_value(css: str, source: str, allow_external: bool, errors: list[str]) -> None:
    decoded = decode_css(css)
    norm = normalize_for_scheme(decoded)
    if DANGEROUS_SCHEME_RE.search(norm):
        errors.append(f"forbidden URI scheme in {source}")
    if not allow_external:
        at_match = CSS_AT_BANNED_RE.search(decoded)
        if at_match:
            errors.append(f"forbidden CSS @{at_match.group(1).lower()} in {source}")
        if HTTP_RE.search(decoded):
            errors.append(f"external HTTP(S) URL in {source}")
    for url_match in CSS_URL_RE.finditer(decoded):
        target = url_match.group(1).strip().strip("\"'").strip()
        target_norm = normalize_for_scheme(target)
        if DANGEROUS_SCHEME_RE.search(target_norm):
            errors.append(f"forbidden URI scheme in url() inside {source}")
        elif not allow_external and not target.startswith("#"):
            errors.append(f"non-fragment url() in {source}: {target!r}")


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

    if max_kb is not None and size_kb > max_kb:
        errors.append(f"size {size_kb:.1f} KB exceeds --max-kb {max_kb:.1f}")

    uncommented = COMMENT_RE.sub("", raw)
    dtd_match = DTD_RE.search(uncommented)
    if dtd_match:
        errors.append(f"forbidden <!{dtd_match.group(1).upper()}> declaration")
    for pi_match in PI_RE.finditer(uncommented):
        pi_target = pi_match.group(1)
        if pi_target.lower() != "xml":
            errors.append(f"forbidden processing instruction <?{pi_target}?>")

    root: ET.Element | None = None
    path_count = 0
    try:
        for event, item in ET.iterparse(io.StringIO(raw), events=("start-ns", "start", "end")):
            if event == "start-ns":
                _, uri = item
                if not allow_external and uri.strip() not in ALLOWED_XMLNS:
                    if HTTP_RE.search(uri) or uri.strip().startswith("//"):
                        errors.append(f"disallowed external namespace URI {uri!r}")
                continue
            elem = item
            if event == "start":
                if root is None:
                    root = elem
                continue

            tag = local_name(elem.tag).lower()
            if tag in {"path", "circle", "rect", "polygon", "polyline", "ellipse", "line"}:
                path_count += 1
            if tag in FORBIDDEN_TAGS:
                errors.append(f"forbidden element <{tag}>")
            if not allow_text and tag in {"text", "tspan"}:
                errors.append(f"contains <{tag}> (outline glyphs to <path> or pass --allow-text)")

            if tag == "style" and elem.text:
                check_css_value(elem.text, "<style>", allow_external, errors)
            elif not allow_external:
                for chunk in (elem.text, elem.tail):
                    if chunk and HTTP_RE.search(chunk):
                        errors.append(f"external HTTP(S) URL in <{tag}> text")

            for attr_name, attr_val in elem.attrib.items():
                short_attr = local_name(attr_name).lower()
                if short_attr.startswith("on"):
                    errors.append(f"forbidden event handler attribute {short_attr!r}")
                if attr_name == f"{{{XML_NS}}}base" and not allow_external:
                    errors.append("forbidden xml:base attribute")

                val_norm = normalize_for_scheme(attr_val)
                if DANGEROUS_SCHEME_RE.search(val_norm):
                    errors.append(f"forbidden URI scheme in {short_attr!r}")

                if short_attr == "style":
                    check_css_value(attr_val, "style attribute", allow_external, errors)
                elif "url(" in attr_val.lower():
                    check_css_value(attr_val, f"{short_attr!r}", allow_external, errors)

                if not allow_external and short_attr in REF_ATTRS:
                    if not attr_val.strip().startswith("#"):
                        errors.append(f"non-fragment reference in {short_attr!r}: {attr_val!r}")
                elif not allow_external and HTTP_RE.search(attr_val):
                    errors.append(f"external HTTP(S) URL in {short_attr!r}: {attr_val!r}")
    except ET.ParseError as exc:
        if errors:
            dedup = list(dict.fromkeys(errors))
            return False, f"FAIL {path}: {'; '.join(dedup)}; invalid XML ({exc})"
        return False, f"FAIL {path}: invalid XML ({exc})"

    if root is None:
        return False, f"FAIL {path}: empty XML document"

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

    dedup_errors = list(dict.fromkeys(errors))
    meta = f"viewBox={viewbox or 'missing'} bytes={size_bytes} shapes={path_count}"
    if dedup_errors:
        return False, f"FAIL {path} ({meta}): " + "; ".join(dedup_errors)
    return True, f"PASS {path} ({meta})"


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate pure-vector SVG files.")
    parser.add_argument("paths", nargs="+", help="SVG files or directories to scan")
    parser.add_argument("--allow-text", action="store_true", help="Allow <text>/<tspan> elements")
    parser.add_argument("--allow-external", action="store_true", help="Allow external http(s) and non-fragment references")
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
