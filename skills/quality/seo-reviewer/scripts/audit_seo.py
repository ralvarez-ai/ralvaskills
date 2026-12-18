#!/usr/bin/env python3
"""SEO signal extraction for a built site directory.

Reads <site>/index.html plus sibling robots.txt and sitemap.xml and prints a
JSON report: head metadata, the Open Graph and Twitter set, JSON-LD types,
h1 text, image alts and a `flags` list (defects first, then warnings).
Never edits anything and never touches the network; live probes are a
separate step of the skill.

Exit codes: 0 no defects, 1 at least one defect, 2 usage or read error.

Usage: python3 audit_seo.py <site-dir>
"""

import json
import os
import re
import sys
from urllib.parse import urlparse

# Character windows are pixel proxies, not documented limits: Google
# documents no length for title or description, only truncation to width
# (~580px title, ~920px description on desktop).
TITLE_WARN = 60
DESC_WARN = 160

OG_REQUIRED = ("og:title", "og:type", "og:image", "og:url")
OG_EXTRA = ("og:description", "og:site_name", "og:locale",
            "og:image:width", "og:image:height", "og:image:alt")

PLACEHOLDER_LABELS = ("example",)
PLACEHOLDER_SUFFIXES = (".test", ".localhost", ".invalid")
PLACEHOLDER_HOSTS = ("localhost", "127.0.0.1")


def _first(pattern, html):
    m = re.search(pattern, html, re.S)
    return m.group(1).strip() if m else None


def _meta(html, kind, key):
    """content of <meta kind="key" content="...">, either attribute order."""
    v = _first(rf'<meta[^>]*{kind}="{re.escape(key)}"[^>]*content="([^"]*)"', html)
    if v is not None:
        return v
    return _first(rf'<meta[^>]*content="([^"]*)"[^>]*{kind}="{re.escape(key)}"', html)


def _is_absolute(url):
    return bool(url) and url.startswith(("http://", "https://"))


def _placeholder_host(url):
    """True for example/.test/localhost-style URLs that must not ship."""
    if not _is_absolute(url):
        return False
    host = (urlparse(url).hostname or "").lower()
    if host in PLACEHOLDER_HOSTS or host.endswith(PLACEHOLDER_SUFFIXES):
        return True
    return any(label in host.split(".") for label in PLACEHOLDER_LABELS)


def audit(site_dir):
    """Return the report dict, or None when site_dir has no index.html."""
    flags = []

    def flag(level, code, detail):
        flags.append({"level": level, "code": code, "detail": detail})

    index = os.path.join(site_dir, "index.html")
    if not os.path.isfile(index):
        return None

    with open(index, encoding="utf-8", errors="replace") as f:
        html = f.read()
    out = {"site": os.path.abspath(site_dir)}

    # --- head metadata -------------------------------------------------
    title = _first(r"<title[^>]*>(.*?)</title>", html)
    out["title"] = title
    out["title_len"] = len(title) if title else 0
    if not title:
        flag("defect", "title-missing", "no <title> element")
    elif len(title) > TITLE_WARN:
        flag("warn", "title-long",
             f"{len(title)} chars > {TITLE_WARN} (pixel proxy; confirm in a SERP preview)")

    desc = _meta(html, "name", "description")
    out["description"] = desc
    out["description_len"] = len(desc) if desc else 0
    if not desc:
        flag("defect", "description-missing", "no meta description")
    elif len(desc) > DESC_WARN:
        flag("warn", "description-long",
             f"{len(desc)} chars > {DESC_WARN} (pixel proxy; SERPs truncate near 160)")

    out["lang"] = _first(r'<html[^>]*\blang="([^"]*)"', html)
    if not out["lang"]:
        flag("warn", "lang-missing", 'no lang attribute on <html>')

    out["viewport"] = _meta(html, "name", "viewport") is not None
    if not out["viewport"]:
        flag("warn", "viewport-missing", "no viewport meta")

    # --- canonical -------------------------------------------------------
    canonical = _first(r'<link[^>]*rel="canonical"[^>]*href="([^"]*)"', html)
    out["canonical"] = canonical
    if not canonical:
        flag("warn", "canonical-missing",
             "no rel=canonical (self-referencing, absolute, on every indexable page)")
    elif not _is_absolute(canonical):
        flag("defect", "canonical-relative", f"canonical must be an absolute URL: {canonical}")
    elif _placeholder_host(canonical):
        flag("defect", "canonical-placeholder",
             f"canonical points at a placeholder host: {canonical}")

    # --- Open Graph ------------------------------------------------------
    og = {prop: _meta(html, "property", prop) for prop in OG_REQUIRED + OG_EXTRA}
    out["og"] = {k.replace(":", "_"): v for k, v in og.items()}
    for prop in OG_REQUIRED:
        if not og[prop]:
            flag("warn", f"og-missing:{prop}", f"required Open Graph property absent: {prop}")
    for prop in ("og:url", "og:image"):
        if _placeholder_host(og[prop]):
            code = prop.replace(":", "-") + "-placeholder"
            flag("defect", code, f"{prop} points at a placeholder host: {og[prop]}")
    if (og["og:image:width"] or og["og:image:height"]) and not og["og:image"]:
        flag("defect", "og-image-dimensions-without-image",
             "og:image:width/height declared but no og:image; the pair is "
             "meaningless and no social preview renders")

    # --- Twitter card ----------------------------------------------------
    out["twitter_card"] = _meta(html, "name", "twitter:card")
    if not out["twitter_card"]:
        flag("warn", "twitter-card-missing", "no twitter:card meta")

    # --- structured data --------------------------------------------------
    jsonld_types = []
    invalid = 0
    blocks = re.findall(
        r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S)
    for i, block in enumerate(blocks):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            invalid += 1
            flag("defect", f"jsonld-invalid[{i}]",
                 "application/ld+json block is not valid JSON")
            continue
        for item in (data if isinstance(data, list) else [data]):
            t = item.get("@type") if isinstance(item, dict) else None
            if isinstance(t, list):
                jsonld_types.extend(str(x) for x in t)
            elif t:
                jsonld_types.append(str(t))
    out["jsonld_types"] = jsonld_types
    out["jsonld_invalid"] = invalid

    # --- headings and images ---------------------------------------------
    h1_raw = re.findall(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    h1_text = [re.sub(r"<[^>]+>", "", h).strip() for h in h1_raw]
    out["h1_count"] = len(h1_raw)
    out["h1_text"] = [t[:120] for t in h1_text]
    if len(h1_raw) != 1:
        flag("warn", f"h1-count:{len(h1_raw)}",
             f"expected exactly one h1, found {len(h1_raw)}")
    for i, raw in enumerate(h1_raw):
        if re.search(r"</[a-zA-Z][^>]*><[a-zA-Z]", raw):
            flag("warn", "h1-joined-elements",
                 f"h1 #{i + 1} joins inline elements with no whitespace; verify "
                 f"the text reads with spaces (extracted: {h1_text[i][:60]!r})")
        # A run-on shows as a lowercase-to-uppercase junction, directly
        # ("whatYou") or across punctuation with no space ("asks.You").
        if re.search(r"[a-z][A-Z]|[a-z][.,!?;:][A-Z]", h1_text[i]):
            flag("warn", "h1-run-on",
                 f"h1 #{i + 1} has a lowercase-to-uppercase junction, likely a "
                 f"missing space: {h1_text[i][:60]!r}")

    imgs = re.findall(r"<img[^>]*>", html)
    out["img_count"] = len(imgs)
    out["img_missing_alt"] = sum(1 for i in imgs if "alt=" not in i)
    if out["img_missing_alt"]:
        flag("warn", f"img-missing-alt:{out['img_missing_alt']}",
             f"{out['img_missing_alt']} of {len(imgs)} img tags have no alt attribute")

    # --- robots.txt -------------------------------------------------------
    robots_path = os.path.join(site_dir, "robots.txt")
    robots = {"present": os.path.isfile(robots_path), "sitemap_line": False,
              "html": False, "content_head": None}
    if robots["present"]:
        with open(robots_path, encoding="utf-8", errors="replace") as f:
            content = f.read()
        robots["content_head"] = content.strip()[:200]
        robots["html"] = content.lstrip()[:1] == "<"
        robots["sitemap_line"] = any(
            line.strip().lower().startswith("sitemap:")
            for line in content.splitlines())
    out["robots"] = robots
    if not robots["present"]:
        flag("warn", "robots-missing", "no robots.txt in the build output")
    elif robots["html"]:
        flag("defect", "robots-html",
             "robots.txt serves HTML (SPA fallback or wrong file); crawlers need text")
    elif not robots["sitemap_line"]:
        flag("warn", "robots-no-sitemap-line",
             "robots.txt has no Sitemap: line naming sitemap.xml")

    # --- sitemap.xml -------------------------------------------------------
    sitemap_path = os.path.join(site_dir, "sitemap.xml")
    sitemap = {"present": os.path.isfile(sitemap_path), "url_count": 0, "hosts": []}
    if sitemap["present"]:
        with open(sitemap_path, encoding="utf-8", errors="replace") as f:
            smx = f.read()
        locs = re.findall(r"<loc>([^<]+)</loc>", smx)
        sitemap["url_count"] = len(locs)
        hosts = sorted({urlparse(u).hostname or "" for u in locs} - {""})
        sitemap["hosts"] = hosts
        relative = [u for u in locs if not _is_absolute(u)]
        if relative:
            flag("warn", f"sitemap-relative:{len(relative)}",
                 "sitemap <loc> entries must be absolute URLs")
        if _is_absolute(canonical):
            chost = urlparse(canonical).hostname
            mismatched = [h for h in hosts if h != chost]
            if mismatched:
                flag("warn", "sitemap-host-mismatch",
                     f"sitemap hosts {mismatched} differ from canonical host {chost}")
        if len(locs) > 50000:
            flag("warn", "sitemap-too-large",
                 f"{len(locs)} URLs; one file holds 50,000 max, use a sitemap index")
    out["sitemap"] = sitemap
    if not sitemap["present"]:
        flag("warn", "sitemap-missing", "no sitemap.xml in the build output")

    out["flags"] = sorted(flags, key=lambda f: (f["level"] != "defect", f["code"]))
    out["flag_counts"] = {
        "defect": sum(1 for f in flags if f["level"] == "defect"),
        "warn": sum(1 for f in flags if f["level"] == "warn"),
    }
    return out


def main(argv):
    if len(argv) != 2:
        print("usage: audit_seo.py <site-dir>", file=sys.stderr)
        return 2
    report = audit(argv[1])
    if report is None:
        print(f"error: no index.html in {argv[1]}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=1, ensure_ascii=False))
    return 1 if report["flag_counts"]["defect"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
