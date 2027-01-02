#!/usr/bin/env python3
"""Freeze a rendered page into baseline.html, so a proposal is a small CSS diff.

Scripts are removed; styles, images and fonts are inlined; the page links proposal.css, where
variants live as `:root[data-v="a"] ...`. Open `baseline.html?v=a` to see variant a.
Only navigates (GET). Capture mock or demo data: whatever is on screen ends up in the file.
"""

from __future__ import annotations

import argparse
import base64
import html as html_lib
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

try:
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright
except ImportError:
    PlaywrightError = Exception  # type: ignore[assignment,misc]
    sync_playwright = None  # type: ignore[assignment]

SERIALIZE_JS = """() => {
  const sheets = [...document.styleSheets, ...document.adoptedStyleSheets].map((s) => {
    try { return { base: s.href || location.href, css: [...s.cssRules].map((r) => r.cssText).join("\\n") }; }
    catch { return { base: s.href, css: null }; }
  });
  for (const f of document.querySelectorAll("input,textarea")) {
    if (f.type === "password") continue;
    if (f.type === "checkbox" || f.type === "radio") f.toggleAttribute("checked", f.checked);
    else if (f.tagName === "TEXTAREA") f.textContent = f.value;
    else f.setAttribute("value", f.value);
  }
  for (const s of document.querySelectorAll("select")) {
    for (const o of s.options) o.toggleAttribute("selected", o.selected);
  }
  for (const c of document.querySelectorAll("canvas")) {
    const img = document.createElement("img");
    try { img.src = c.toDataURL(); } catch { continue; }
    img.className = c.className;
    img.style.cssText = c.style.cssText + `;width:${c.clientWidth}px;height:${c.clientHeight}px`;
    c.replaceWith(img);
  }
  for (const i of document.images) { i.src = i.currentSrc || i.src; i.removeAttribute("srcset"); }
  document.querySelectorAll("picture source,script,noscript,link[rel=stylesheet],link[rel*=preload]")
    .forEach((e) => e.remove());
  for (const st of [...document.querySelectorAll("style")]) {
    if (!st.closest("svg")) st.remove();
  }
  for (const meta of [...document.querySelectorAll("meta[http-equiv]")]) {
    if ((meta.getAttribute("http-equiv") || "").trim().toLowerCase() === "refresh") meta.remove();
  }
  for (const frame of document.querySelectorAll("iframe")) {
    frame.removeAttribute("src");
    frame.removeAttribute("srcdoc");
  }
  const dangerAttrs = new Set(["href", "action", "formaction", "xlink:href"]);
  for (const e of document.querySelectorAll("*")) {
    for (const a of [...e.attributes]) {
      const name = a.name.toLowerCase();
      if (name.startsWith("on")) {
        e.removeAttribute(a.name);
        continue;
      }
      if (dangerAttrs.has(name)) {
        const normalized = (a.value || "").replace(/[\\u0000-\\u0020\\u007f]+/g, "").toLowerCase();
        if (normalized.startsWith("javascript:") || normalized.startsWith("vbscript:")) {
          e.removeAttribute(a.name);
        }
      }
    }
  }
  return { sheets, images: [...new Set([...document.images].map((i) => i.src))], html: document.documentElement.outerHTML };
}"""

SWITCH = "<script>var v=new URLSearchParams(location.search).get('v');if(v)document.documentElement.dataset.v=v</script>"

ALLOWED_FETCH_SCHEMES = {"http", "https"}
RAW_TEXT_TAGS = {"script", "style", "textarea", "title"}
DANGER_URL_ATTRS = {"href", "action", "formaction", "xlink:href"}


def is_safe_fetch_url(url: str) -> bool:
    """Only allow http and https URLs for network fetching; block file:// and other schemes."""
    scheme = urlparse(url.strip()).scheme.lower()
    return scheme in ALLOWED_FETCH_SCHEMES


def data_uri(page, url: str) -> str | None:
    stripped = url.strip()
    if stripped.lower().startswith("data:"):
        return stripped
    if not is_safe_fetch_url(stripped):
        return None
    try:
        response = page.request.get(stripped)
    except PlaywrightError:
        return None
    if not response.ok:
        return None
    kind = response.headers.get("content-type", "application/octet-stream").split(";")[0]
    return f"data:{kind};base64,{base64.b64encode(response.body()).decode()}"


def _is_dangerous_url(value: str) -> bool:
    unescaped = html_lib.unescape(value)
    normalized = re.sub(r"[\x00-\x20\x7f]+", "", unescaped).lower()
    return normalized.startswith(("javascript:", "vbscript:"))


def escape_style_text(css: str) -> str:
    """Prevent </style sequences from terminating an HTML <style> element without corrupting CSS.

    Inside CSS string literals, replace `<` with CSS hex escape `\\3c `.
    Inside CSS comments (or bare CSS text), break the tag with `< /style`.
    """
    out: list[str] = []
    i = 0
    n = len(css)
    close_re = re.compile(r"</style", re.IGNORECASE)
    while i < n:
        ch = css[i]
        if ch in ('"', "'"):
            quote = ch
            j = i + 1
            while j < n:
                if css[j] == "\\":
                    j += 2
                    continue
                if css[j] == quote:
                    j += 1
                    break
                j += 1
            token = css[i:j]
            out.append(close_re.sub(r"\\3c /style", token))
            i = j
            continue
        if ch == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            j = n if end == -1 else end + 2
            token = css[i:j]
            out.append(close_re.sub("< /style", token))
            i = j
            continue
        if ch == "<" and css[i : i + 7].lower() == "</style":
            out.append("< /style")
            i += 7
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def inline_css(page, css: str, base: str, missing: list[str]) -> str:
    """Inline url(...) references in CSS, respecting comments, strings, quotes, and nested parens."""
    out: list[str] = []
    i = 0
    n = len(css)
    while i < n:
        ch = css[i]
        # Preserve CSS comments untouched.
        if ch == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            j = n if end == -1 else end + 2
            out.append(css[i:j])
            i = j
            continue
        # Preserve CSS string literals untouched.
        if ch in ('"', "'"):
            quote = ch
            j = i + 1
            while j < n:
                if css[j] == "\\":
                    j += 2
                    continue
                if css[j] == quote:
                    j += 1
                    break
                j += 1
            out.append(css[i:j])
            i = j
            continue
        # Match url( case-insensitively with non-ident boundary.
        if (
            (ch == "u" or ch == "U")
            and (i == 0 or not re.match(r"[\w-]", css[i - 1]))
            and css[i : i + 4].lower() == "url("
        ):
            j = i + 4
            while j < n and css[j] in " \t\r\n":
                j += 1
            if j < n and css[j] in ('"', "'"):
                quote = css[j]
                k = j + 1
                while k < n:
                    if css[k] == "\\":
                        k += 2
                        continue
                    if css[k] == quote:
                        break
                    k += 1
                if k >= n:
                    out.append(css[i:])
                    break
                raw_url = css[j + 1 : k].strip()
                m = k + 1
                while m < n and css[m] in " \t\r\n":
                    m += 1
                if m < n and css[m] == ")":
                    end_pos = m + 1
                    orig = css[i:end_pos]
                    out.append(_resolve_css_url(page, orig, raw_url, base, missing))
                    i = end_pos
                    continue
                out.append(css[i])
                i += 1
                continue
            # Unquoted url(...): balance nested parentheses and handle backslash escapes.
            k = j
            depth = 1
            while k < n and depth > 0:
                ck = css[k]
                if ck == "\\":
                    k += 2
                    continue
                if ck == "(":
                    depth += 1
                elif ck == ")":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
            if depth != 0:
                out.append(css[i:])
                break
            raw_url = css[j:k].strip()
            end_pos = k + 1
            orig = css[i:end_pos]
            out.append(_resolve_css_url(page, orig, raw_url, base, missing))
            i = end_pos
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _resolve_css_url(page, orig: str, url: str, base: str, missing: list[str]) -> str:
    if not url or url.startswith("#") or url.lower().startswith("data:"):
        return orig
    if urlparse(url).scheme.lower() in {"file", "javascript", "vbscript"}:
        missing.append(url)
        return orig
    if not base and not is_safe_fetch_url(url):
        missing.append(url)
        return orig
    full = urljoin(base, url) if base else url
    if not is_safe_fetch_url(full):
        missing.append(full)
        return orig
    if uri := data_uri(page, full):
        return f'url("{uri}")'
    missing.append(full)
    return orig


def _scan_tag_end(html: str, start: int) -> int:
    """Find the closing '>' of an HTML tag starting at '<', respecting quoted attributes."""
    i = start + 1
    n = len(html)
    while i < n:
        ch = html[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n and html[i] != quote:
                i += 1
        elif ch == ">":
            return i
        i += 1
    return -1


def _find_closing_tag(html: str, tag: str, pos: int) -> int:
    """Find end index of matching closing tag </tag> (case-insensitive) from pos."""
    pat = re.compile(rf"</{re.escape(tag)}(?=[\s>/])[^>]*>", re.IGNORECASE)
    match = pat.search(html, pos)
    return match.end() if match else len(html)


def _find_style_end_match(html: str, pos: int, is_svg: bool) -> re.Match[str] | None:
    """Find closing </style> tag; for SVG style blocks skip CSS strings and comments."""
    pat = re.compile(r"</style(?=[\s>/])[^>]*>", re.IGNORECASE)
    if not is_svg:
        return pat.search(html, pos)
    i = pos
    n = len(html)
    while i < n:
        ch = html[i]
        if ch in ('"', "'"):
            quote = ch
            i += 1
            while i < n:
                if html[i] == "\\":
                    i += 2
                    continue
                if html[i] == quote:
                    i += 1
                    break
                i += 1
            continue
        if ch == "/" and i + 1 < n and html[i + 1] == "*":
            end = html.find("*/", i + 2)
            i = n if end == -1 else end + 2
            continue
        if ch == "<":
            m = pat.match(html, i)
            if m:
                return m
        i += 1
    return None


def _rewrite_open_tag_attrs(
    tag_text: str,
    tag_name: str,
    *,
    inline_style_fn=None,
) -> str:
    """Sanitize dangerous attrs and optionally inline style='' url(...) on an opening tag."""
    head_match = re.match(r"^<[A-Za-z0-9:_-]+", tag_text)
    if not head_match:
        return tag_text
    pos = head_match.end()
    n = len(tag_text)
    out = [head_match.group(0)]
    attr_re = re.compile(
        r"""(\s+)([A-Za-z_:][A-Za-z0-9_.:-]*)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+)))?"""
    )
    while pos < n:
        m = attr_re.match(tag_text, pos)
        if not m:
            out.append(tag_text[pos:])
            break
        ws, attr_name = m.group(1), m.group(2)
        dq, sq, uq = m.group(3), m.group(4), m.group(5)
        lower = attr_name.lower()
        val = dq if dq is not None else (sq if sq is not None else (uq or ""))
        if lower.startswith("on"):
            pos = m.end()
            continue
        if tag_name == "iframe" and lower in {"src", "srcdoc"}:
            pos = m.end()
            continue
        if lower in DANGER_URL_ATTRS and _is_dangerous_url(val):
            pos = m.end()
            continue
        if lower == "style" and inline_style_fn is not None and (dq is not None or sq is not None or uq is not None):
            quote = '"' if dq is not None else ("'" if sq is not None else '"')
            raw_css = html_lib.unescape(val)
            new_css = inline_style_fn(raw_css)
            escaped = html_lib.escape(new_css, quote=False)
            if quote == '"':
                escaped = escaped.replace('"', "&quot;")
            else:
                escaped = escaped.replace("'", "&#x27;")
            out.append(f"{ws}{attr_name}={quote}{escaped}{quote}")
            pos = m.end()
            continue
        out.append(m.group(0))
        pos = m.end()
    return "".join(out)


def _is_meta_refresh(tag_text: str) -> bool:
    m = re.search(
        r"""\bhttp-equiv\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""",
        tag_text,
        re.IGNORECASE,
    )
    if not m:
        return False
    val = (m.group(1) or m.group(2) or m.group(3) or "").strip().lower()
    return val == "refresh"


def transform_html(
    html: str,
    *,
    page=None,
    base: str = "",
    missing: list[str] | None = None,
) -> str:
    """Sanitize HTML, inline style='' url(...) and <svg><style> blocks, respecting comments and raw-text elements."""
    miss = missing if missing is not None else []
    style_fn = (lambda css: inline_css(page, css, base, miss)) if page is not None else None
    out: list[str] = []
    i = 0
    n = len(html)
    svg_depth = 0
    while i < n:
        lt = html.find("<", i)
        if lt == -1:
            out.append(html[i:])
            break
        out.append(html[i:lt])
        if html.startswith("<!--", lt):
            end = html.find("-->", lt + 4)
            j = n if end == -1 else end + 3
            out.append(html[lt:j])
            i = j
            continue
        if html.startswith(("<!", "<?"), lt):
            end = _scan_tag_end(html, lt)
            j = n if end == -1 else end + 1
            out.append(html[lt:j])
            i = j
            continue
        close_m = re.match(r"</([A-Za-z][A-Za-z0-9:_-]*)\s*>", html[lt:])
        if close_m:
            cname = close_m.group(1).lower()
            if cname == "svg" and svg_depth > 0:
                svg_depth -= 1
            out.append(close_m.group(0))
            i = lt + close_m.end()
            continue
        open_m = re.match(r"<([A-Za-z][A-Za-z0-9:_-]*)(?=[\s/>])", html[lt:])
        if not open_m:
            out.append("<")
            i = lt + 1
            continue
        tag_name = open_m.group(1).lower()
        tag_end = _scan_tag_end(html, lt)
        if tag_end == -1:
            out.append(html[lt:])
            break
        tag_text = html[lt : tag_end + 1]
        self_closing = tag_text.rstrip().endswith("/>")
        if tag_name == "meta" and _is_meta_refresh(tag_text):
            i = tag_end + 1
            continue
        new_tag = _rewrite_open_tag_attrs(tag_text, tag_name, inline_style_fn=style_fn)
        out.append(new_tag)
        if tag_name == "svg" and not self_closing:
            svg_depth += 1
        if tag_name in RAW_TEXT_TAGS and not self_closing:
            if tag_name == "style":
                cm = _find_style_end_match(html, tag_end + 1, is_svg=svg_depth > 0)
            else:
                close_pat = re.compile(rf"</{re.escape(tag_name)}(?=[\s>/])[^>]*>", re.IGNORECASE)
                cm = close_pat.search(html, tag_end + 1)
            if cm:
                inner = html[tag_end + 1 : cm.start()]
                if tag_name == "style":
                    if style_fn is not None and svg_depth > 0:
                        inner = style_fn(inner)
                    inner = escape_style_text(inner)
                out.append(inner)
                out.append(cm.group(0))
                i = cm.end()
            else:
                inner = html[tag_end + 1 :]
                if tag_name == "style":
                    if style_fn is not None and svg_depth > 0:
                        inner = style_fn(inner)
                    inner = escape_style_text(inner)
                out.append(inner)
                i = n
            continue
        i = tag_end + 1
    return "".join(out)


def inject_into_head(html: str, head: str) -> str:
    """Insert `head` before the first real </head> outside comments and raw-text elements (case-insensitive)."""
    i = 0
    n = len(html)
    while i < n:
        lt = html.find("<", i)
        if lt == -1:
            break
        if html.startswith("<!--", lt):
            end = html.find("-->", lt + 4)
            if end == -1:
                break
            i = end + 3
            continue
        if html.startswith(("<!", "<?"), lt):
            end = _scan_tag_end(html, lt)
            if end == -1:
                break
            i = end + 1
            continue
        head_close = re.match(r"</head\s*>", html[lt:], re.IGNORECASE)
        if head_close:
            return html[:lt] + head + html[lt:]
        open_m = re.match(r"<([A-Za-z][A-Za-z0-9:_-]*)(?=[\s/>])", html[lt:])
        if open_m:
            tag_name = open_m.group(1).lower()
            tag_end = _scan_tag_end(html, lt)
            if tag_end == -1:
                break
            if tag_name in RAW_TEXT_TAGS and not html[lt : tag_end + 1].rstrip().endswith("/>"):
                i = _find_closing_tag(html, tag_name, tag_end + 1)
                continue
            i = tag_end + 1
            continue
        i = lt + 1
    return head + html


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url")
    parser.add_argument("outdir", type=Path)
    parser.add_argument("--ready", help="selector proving real content is there")
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--theme", choices=["light", "dark"], default="light")
    parser.add_argument("--storage-state")
    parser.add_argument("--timeout", type=int, default=20000)
    args = parser.parse_args()

    if sync_playwright is None:
        print("playwright is required to capture snapshots (pip install playwright)", file=sys.stderr)
        return 1

    missing: list[str] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": args.width, "height": 900},
            color_scheme=args.theme,
            reduced_motion="reduce",
            storage_state=args.storage_state,
        )
        page = context.new_page()
        page.goto(args.url, timeout=args.timeout)
        if args.ready:
            page.wait_for_selector(args.ready, timeout=args.timeout)
        else:
            page.wait_for_load_state("networkidle", timeout=args.timeout)
        page_base = page.url
        # A blocked font request can leave document.fonts.ready pending forever.
        page.evaluate("Promise.race([document.fonts.ready, new Promise((r) => setTimeout(r, 3000))])")
        snap = page.evaluate(SERIALIZE_JS)

        styles = []
        for sheet in snap["sheets"]:
            base = sheet["base"] or ""
            css = sheet["css"]
            if css is None:
                if not base:
                    css = ""
                elif not is_safe_fetch_url(base):
                    css = ""
                    missing.append(base)
                else:
                    try:
                        response = page.request.get(base)
                        css = response.text() if response.ok else ""
                        if not response.ok:
                            missing.append(base)
                    except PlaywrightError:
                        css = ""
                        missing.append(base)
            styles.append(inline_css(page, css, base, missing))

        html = snap["html"]
        src_map: dict[str, str] = {}
        for src in snap["images"]:
            if src and not src.lower().startswith("data:"):
                if uri := data_uri(page, src):
                    src_map[src.replace("&", "&amp;").replace('"', "&quot;")] = uri
                else:
                    missing.append(src)
        if src_map:
            html = re.sub(
                r"""(?<=\s)(src\s*=\s*)(["'])([^"']+)\2""",
                lambda m: m.group(1) + m.group(2) + src_map[m.group(3)] + m.group(2)
                if m.group(3) in src_map
                else m.group(0),
                html,
            )
        html = transform_html(html, page=page, base=page_base, missing=missing)
        browser.close()

    # Keep each stylesheet in its own <style> so @import at the top of later sheets stays valid.
    style_tags = "".join(
        "<style>" + escape_style_text(css) + "</style>"
        for css in styles
        if css
    )
    head = style_tags + '<link rel="stylesheet" href="proposal.css">' + SWITCH
    args.outdir.mkdir(parents=True, exist_ok=True)
    target = args.outdir / "baseline.html"
    target.write_text("<!doctype html>\n" + inject_into_head(html, head), encoding="utf-8")
    proposal = args.outdir / "proposal.css"
    if not proposal.exists():
        proposal.write_text('/* :root[data-v="a"] { --accent: ...; } */\n', encoding="utf-8")
    print(f"{target} ({target.stat().st_size // 1024} KB, do not read it whole; grep for selectors)")
    print(f"{proposal} (write variants here)")
    for url in missing:
        print(f"not inlined: {url}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
