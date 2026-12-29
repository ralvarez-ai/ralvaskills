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
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlparse

# Character windows are pixel proxies, not documented limits: Google
# documents no length for title or description, only truncation to width
# (~580px title, ~920px description on desktop).
TITLE_WARN = 60
DESC_WARN = 160
SITEMAP_MAX_BYTES = 50 * 1024 * 1024

OG_REQUIRED = ("og:title", "og:type", "og:image", "og:url")
OG_EXTRA = ("og:description", "og:site_name", "og:locale",
            "og:image:width", "og:image:height", "og:image:alt")

PLACEHOLDER_LABELS = ("example",)
PLACEHOLDER_SUFFIXES = (".test", ".localhost", ".invalid")
PLACEHOLDER_HOSTS = ("localhost", "127.0.0.1")
SKIP_SUBPAGES = {"404.html", "404/index.html"}


class _PageParser(HTMLParser):
    """Extract head metadata, JSON-LD blocks, h1 content and img alt state."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.in_body = False
        self.in_svg = 0
        self.in_title = False
        self.title_parts = None
        self.meta_name = {}
        self.meta_name_all = {}
        self.meta_property = {}
        self.meta_property_all = {}
        self.meta_refresh = None
        self.robots_meta = []
        self.canonicals = []
        self.in_jsonld = False
        self.jsonld_parts = []
        self.jsonld_blocks = []
        self.h1_depth = 0
        self.h1_parts = []
        self.h1_after_endtag = False
        self.h1_joined = False
        self.h1s = []
        self.img_count = 0
        self.img_missing_alt = 0

    def handle_starttag(self, tag, attrs):
        attr_map = {k: ("" if v is None else v.strip()) for k, v in attrs}
        if tag == "html" and self.lang is None and "lang" in attr_map:
            self.lang = attr_map["lang"] or None
        elif tag == "body":
            self.in_body = True
        elif tag == "svg":
            self.in_svg += 1
        elif tag == "title" and not self.in_body and self.in_svg == 0 and self.title_parts is None:
            self.in_title = True
            self.title_parts = []
        elif tag == "meta" and not self.in_body and self.in_svg == 0:
            name = attr_map.get("name", "").lower()
            prop = attr_map.get("property", "").lower()
            http_equiv = attr_map.get("http-equiv", "").lower()
            content = attr_map.get("content")
            if http_equiv == "refresh" and content is not None and self.meta_refresh is None:
                self.meta_refresh = content
            if name and content is not None:
                self.meta_name.setdefault(name, content)
                self.meta_name_all.setdefault(name, []).append(content)
                if name in ("robots", "googlebot"):
                    self.robots_meta.append((name, content))
            if prop and content is not None:
                self.meta_property.setdefault(prop, content)
                self.meta_property_all.setdefault(prop, []).append(content)
        elif tag == "link" and not self.in_body and self.in_svg == 0:
            rel_tokens = attr_map.get("rel", "").lower().split()
            if "canonical" in rel_tokens and "href" in attr_map:
                self.canonicals.append(attr_map["href"])
        elif tag == "script":
            stype = attr_map.get("type", "").split(";", 1)[0].strip().lower()
            if stype == "application/ld+json":
                self.in_jsonld = True
                self.jsonld_parts = []
        elif tag == "h1":
            if self.h1_depth == 0:
                self.h1_parts = []
                self.h1_after_endtag = False
                self.h1_joined = False
            self.h1_depth += 1
        elif self.h1_depth > 0:
            if self.h1_after_endtag:
                self.h1_joined = True
            self.h1_after_endtag = False
        if tag == "img":
            self.img_count += 1
            if "alt" not in attr_map:
                self.img_missing_alt += 1

    def handle_endtag(self, tag):
        if tag == "svg" and self.in_svg > 0:
            self.in_svg -= 1
        elif tag == "title" and self.in_title:
            self.in_title = False
        elif tag == "script" and self.in_jsonld:
            self.in_jsonld = False
            self.jsonld_blocks.append("".join(self.jsonld_parts))
        elif tag == "h1" and self.h1_depth > 0:
            self.h1_depth -= 1
            if self.h1_depth == 0:
                self.h1s.append(("".join(self.h1_parts).strip(), self.h1_joined))
        elif self.h1_depth > 0:
            self.h1_after_endtag = True

    def handle_data(self, data):
        if self.in_title and self.title_parts is not None:
            self.title_parts.append(data)
        if self.in_jsonld:
            self.jsonld_parts.append(data)
        if self.h1_depth > 0:
            self.h1_parts.append(data)
            if data:
                self.h1_after_endtag = False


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


def _collect_jsonld_types(node, out):
    if isinstance(node, list):
        for item in node:
            _collect_jsonld_types(item, out)
        return
    if not isinstance(node, dict):
        return
    t = node.get("@type")
    if isinstance(t, list):
        out.extend(str(x) for x in t)
    elif t:
        out.append(str(t))
    graph = node.get("@graph")
    if graph is not None:
        _collect_jsonld_types(graph, out)


def _parse_robots(content):
    """Return (has_user_agent, disallow_all, sitemap_urls)."""
    agents = []
    saw_rule = False
    has_user_agent = False
    disallow_all = False
    sitemap_urls = []
    for raw in content.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            has_user_agent = True
            if saw_rule:
                agents = []
                saw_rule = False
            agents.append(value.lower())
        elif key == "sitemap":
            if value:
                sitemap_urls.append(value)
        else:
            saw_rule = True
            if key == "disallow" and value == "/" and "*" in agents:
                disallow_all = True
    return has_user_agent, disallow_all, sitemap_urls


def _check_duplicates(flag, code_prefix, label, values):
    if len(values) <= 1:
        return
    if len(set(values)) > 1:
        flag("defect", f"{code_prefix}-duplicate",
             f"found {len(values)} conflicting {label} tags: {values}")
    else:
        flag("warn", f"{code_prefix}-duplicate",
             f"found {len(values)} identical {label} tags")


def _local_tag(tag):
    return tag.rsplit("}", 1)[-1].lower()


def _audit_page(html, page_rel=None):
    """Parse one HTML page and return its extracted signals and flags."""
    flags = []

    def flag(level, code, detail):
        entry = {"level": level, "code": code, "detail": detail}
        if page_rel is not None:
            entry["page"] = page_rel
            entry["detail"] = f"[{page_rel}] {detail}"
        flags.append(entry)

    parser = _PageParser()
    parser.feed(html)
    parser.close()

    out = {}
    robots_meta = [content for _, content in parser.robots_meta]
    out["robots_meta"] = robots_meta or None
    is_noindex = False
    for name, content in parser.robots_meta:
        directives = {part.strip().lower() for part in content.split(",") if part.strip()}
        if "noindex" in directives or "none" in directives:
            is_noindex = True
            if page_rel is None:
                flag("defect", "robots-noindex", f"meta {name} blocks indexing: {content}")
    out["is_noindex"] = is_noindex

    out["meta_refresh"] = parser.meta_refresh
    is_redirect = bool(parser.meta_refresh)
    out["is_redirect"] = is_redirect
    if is_redirect:
        flag("warn", "redirect-meta-refresh",
             f"meta refresh redirect ({parser.meta_refresh}); prefer an HTTP 301 redirect")

    skip_content_checks = is_redirect or (is_noindex and page_rel is not None)

    # head metadata
    title = "".join(parser.title_parts).strip() if parser.title_parts is not None else None
    out["title"] = title
    out["title_len"] = len(title) if title else 0
    if not title and not is_redirect:
        flag("defect", "title-missing", "no <title> element")
    elif title and len(title) > TITLE_WARN:
        flag("warn", "title-long",
             f"{len(title)} chars > {TITLE_WARN} (pixel proxy; confirm in a SERP preview)")

    desc = parser.meta_name.get("description")
    out["description"] = desc
    out["description_len"] = len(desc) if desc else 0
    if not desc and not skip_content_checks:
        flag("defect", "description-missing", "no meta description")
    elif desc and len(desc) > DESC_WARN:
        flag("warn", "description-long",
             f"{len(desc)} chars > {DESC_WARN} (pixel proxy; SERPs truncate near 160)")
    _check_duplicates(flag, "description", "meta description",
                      parser.meta_name_all.get("description", []))

    out["lang"] = parser.lang
    if not out["lang"]:
        flag("warn", "lang-missing", "no lang attribute on <html>")

    out["viewport"] = "viewport" in parser.meta_name
    if not out["viewport"] and not is_redirect:
        flag("warn", "viewport-missing", "no viewport meta")

    # canonical
    canonical = parser.canonicals[0] if parser.canonicals else None
    out["canonical"] = canonical
    if is_noindex and page_rel is not None and canonical:
        flag("defect", "noindex-has-canonical",
             f"noindex page declares rel=canonical: {canonical}")
    elif not canonical and not skip_content_checks:
        flag("warn", "canonical-missing",
             "no rel=canonical (self-referencing, absolute, on every indexable page)")
    elif canonical and not _is_absolute(canonical):
        flag("defect", "canonical-relative", f"canonical must be an absolute URL: {canonical}")
    elif canonical and _placeholder_host(canonical):
        flag("defect", "canonical-placeholder",
             f"canonical points at a placeholder host: {canonical}")
    if len(parser.canonicals) > 1:
        level = "defect" if len(set(parser.canonicals)) > 1 else "warn"
        flag(level, "canonical-multiple", f"found {len(parser.canonicals)} rel=canonical links")

    # Open Graph
    og = {prop: parser.meta_property.get(prop) for prop in OG_REQUIRED + OG_EXTRA}
    out["og"] = {k.replace(":", "_"): v for k, v in og.items()}
    for prop in OG_REQUIRED + ("og:description",):
        _check_duplicates(flag, prop.replace(":", "-"), prop,
                          parser.meta_property_all.get(prop, []))
    if not skip_content_checks:
        for prop in OG_REQUIRED:
            if not og[prop]:
                flag("warn", f"og-missing:{prop}", f"required Open Graph property absent: {prop}")
    for prop in ("og:url", "og:image"):
        value = og[prop]
        if value and not _is_absolute(value):
            code = prop.replace(":", "-") + "-relative"
            flag("defect", code, f"{prop} must be an absolute URL: {value}")
        elif _placeholder_host(value):
            code = prop.replace(":", "-") + "-placeholder"
            flag("defect", code, f"{prop} points at a placeholder host: {value}")
    if canonical and og["og:url"] and _is_absolute(canonical) and _is_absolute(og["og:url"]):
        if canonical != og["og:url"]:
            flag("warn", "og-url-canonical-mismatch",
                 f"og:url ({og['og:url']}) differs from canonical ({canonical})")
    if (canonical and og["og:image"] and _is_absolute(canonical) and _is_absolute(og["og:image"])
            and not _placeholder_host(canonical) and not _placeholder_host(og["og:image"])):
        chost = (urlparse(canonical).hostname or "").lower()
        ihost = (urlparse(og["og:image"]).hostname or "").lower()
        if chost and ihost and chost != ihost:
            flag("warn", "og-image-host-mismatch",
                 f"og:image host ({ihost}) differs from canonical host ({chost}); "
                 "verify it is an intentional CDN and not a stale origin")
    if og["og:image"] and not og["og:image:alt"]:
        flag("warn", "og-image-alt-missing", "og:image is set without og:image:alt")
    if (og["og:image:width"] or og["og:image:height"]) and not og["og:image"]:
        flag("defect", "og-image-dimensions-without-image",
             "og:image:width/height declared but no og:image; the pair is "
             "meaningless and no social preview renders")

    # Twitter card
    out["twitter_card"] = parser.meta_name.get("twitter:card")
    out["twitter_image"] = parser.meta_name.get("twitter:image")
    _check_duplicates(flag, "twitter-card", "twitter:card",
                      parser.meta_name_all.get("twitter:card", []))
    _check_duplicates(flag, "twitter-image", "twitter:image",
                      parser.meta_name_all.get("twitter:image", []))
    if not skip_content_checks:
        if not out["twitter_card"]:
            flag("warn", "twitter-card-missing", "no twitter:card meta")
        elif out["twitter_card"].lower() == "summary_large_image" and not out["twitter_image"]:
            flag("warn", "twitter-image-missing",
                 "twitter:card is summary_large_image without twitter:image")

    # structured data
    jsonld_types = []
    invalid = 0
    for i, block in enumerate(parser.jsonld_blocks):
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            invalid += 1
            flag("defect", f"jsonld-invalid[{i}]",
                 "application/ld+json block is not valid JSON")
            continue
        _collect_jsonld_types(data, jsonld_types)
    out["jsonld_types"] = jsonld_types
    out["jsonld_invalid"] = invalid

    # headings and images
    h1_text = [text for text, _ in parser.h1s]
    out["h1_count"] = len(parser.h1s)
    out["h1_text"] = [t[:120] for t in h1_text]
    if len(parser.h1s) != 1 and not (skip_content_checks and len(parser.h1s) == 0):
        flag("warn", f"h1-count:{len(parser.h1s)}",
             f"expected exactly one h1, found {len(parser.h1s)}")
    for i, (text, joined) in enumerate(parser.h1s):
        if joined:
            flag("warn", "h1-joined-elements",
                 f"h1 #{i + 1} joins inline elements with no whitespace; verify "
                 f"the text reads with spaces (extracted: {text[:60]!r})")
        # A run-on across a sentence junction: missing space after terminal
        # punctuation ("asks.You"). A bare lowercase-to-uppercase junction is
        # not evidence: camelCase words (RalvaSend, macOS) produce it.
        if re.search(r"[a-z][.,!?;:][A-Z]", text):
            flag("warn", "h1-run-on",
                 f"h1 #{i + 1} runs sentences together with no space after "
                 f"the punctuation: {text[:60]!r}")

    out["img_count"] = parser.img_count
    out["img_missing_alt"] = parser.img_missing_alt
    if out["img_missing_alt"]:
        flag("warn", f"img-missing-alt:{out['img_missing_alt']}",
             f"{out['img_missing_alt']} of {out['img_count']} img tags have no alt attribute")

    return out, flags


def _iter_subpages(site_dir):
    subpages = []
    for dirpath, dirnames, filenames in os.walk(site_dir):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d != "node_modules")
        for fname in sorted(filenames):
            if not fname.lower().endswith(".html"):
                continue
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, site_dir).replace(os.sep, "/")
            if rel == "index.html" or rel in SKIP_SUBPAGES:
                continue
            subpages.append((rel, full))
    return subpages


def audit(site_dir):
    """Return the report dict, or None when site_dir has no index.html."""
    index = os.path.join(site_dir, "index.html")
    if not os.path.isfile(index):
        return None

    with open(index, encoding="utf-8", errors="replace") as f:
        html = f.read()
    out = {"site": os.path.abspath(site_dir)}
    root_data, flags = _audit_page(html)
    out.update(root_data)
    canonical = out["canonical"]

    def flag(level, code, detail):
        flags.append({"level": level, "code": code, "detail": detail})

    # subpages in multi-page dists
    pages = []
    subpage_meta = []
    for rel, full in _iter_subpages(site_dir):
        with open(full, encoding="utf-8", errors="replace") as f:
            sub_html = f.read()
        sub_data, sub_flags = _audit_page(sub_html, page_rel=rel)
        pages.append({
            "path": rel,
            "title": sub_data["title"],
            "canonical": sub_data["canonical"],
            "robots_meta": sub_data["robots_meta"],
            "is_redirect": sub_data["is_redirect"],
            "flag_count": len(sub_flags),
        })
        subpage_meta.append((rel, sub_data))
        flags.extend(sub_flags)
    out["pages"] = pages

    # robots.txt
    robots_path = os.path.join(site_dir, "robots.txt")
    robots = {"present": os.path.isfile(robots_path), "has_user_agent": False,
              "sitemap_line": False, "sitemap_urls": [],
              "html": False, "disallow_all": False, "content_head": None}
    if robots["present"]:
        with open(robots_path, encoding="utf-8", errors="replace") as f:
            content = f.read()
        robots["content_head"] = content.strip()[:200]
        robots["html"] = content.lstrip()[:1] == "<"
        if not robots["html"]:
            has_ua, disallow_all, sm_urls = _parse_robots(content)
            robots["has_user_agent"] = has_ua
            robots["disallow_all"] = disallow_all
            robots["sitemap_urls"] = sm_urls
            robots["sitemap_line"] = bool(sm_urls)
    out["robots"] = robots
    if not robots["present"]:
        flag("warn", "robots-missing", "no robots.txt in the build output")
    elif robots["html"]:
        flag("defect", "robots-html",
             "robots.txt serves HTML (SPA fallback or wrong file); crawlers need text")
    else:
        if not robots["has_user_agent"]:
            flag("warn", "robots-no-user-agent",
                 "robots.txt has no User-agent: directive (e.g. bare Content Signals comment block)")
        if robots["disallow_all"]:
            flag("defect", "robots-disallow-all",
                 "robots.txt disallows all crawlers (User-agent: * / Disallow: /)")
        if not robots["sitemap_line"]:
            flag("warn", "robots-no-sitemap-line",
                 "robots.txt has no Sitemap: line naming sitemap.xml")
        for sm_url in robots["sitemap_urls"]:
            if not _is_absolute(sm_url):
                flag("warn", "robots-sitemap-relative",
                     f"robots.txt Sitemap: URL must be absolute: {sm_url}")
            elif _is_absolute(canonical):
                chost = (urlparse(canonical).hostname or "").lower()
                shost = (urlparse(sm_url).hostname or "").lower()
                if chost and shost and chost != shost:
                    flag("warn", "robots-sitemap-host-mismatch",
                         f"robots.txt Sitemap: host ({shost}) differs from canonical host ({chost})")

    # sitemap.xml
    sitemap_path = os.path.join(site_dir, "sitemap.xml")
    sitemap = {"present": os.path.isfile(sitemap_path), "url_count": 0, "duplicate_locs": [],
               "hosts": [], "html": False, "valid": False, "size_bytes": 0}
    locs = []
    if sitemap["present"]:
        size_bytes = os.path.getsize(sitemap_path)
        sitemap["size_bytes"] = size_bytes
        if size_bytes > SITEMAP_MAX_BYTES:
            flag("defect", "sitemap-too-large-bytes",
                 f"sitemap.xml is {size_bytes} bytes > {SITEMAP_MAX_BYTES} bytes uncompressed")
        else:
            with open(sitemap_path, encoding="utf-8", errors="replace") as f:
                smx = f.read()
            head = smx.lstrip().lower()
            if head.startswith(("<!doctype html", "<html")):
                sitemap["html"] = True
                flag("defect", "sitemap-html",
                     "sitemap.xml serves HTML (SPA fallback or wrong file); crawlers need XML")
            else:
                try:
                    root = ET.fromstring(smx)
                except ET.ParseError as err:
                    flag("defect", "sitemap-invalid", f"sitemap.xml is not valid XML: {err}")
                else:
                    root_tag = _local_tag(root.tag)
                    if root_tag not in ("urlset", "sitemapindex"):
                        flag("defect", "sitemap-invalid",
                             f"unexpected sitemap.xml root element: {root_tag}")
                    else:
                        sitemap["valid"] = True
                        locs = [
                            (el.text or "").strip()
                            for el in root.iter()
                            if _local_tag(el.tag) == "loc" and (el.text or "").strip()
                        ]
                        sitemap["url_count"] = len(locs)
                        seen_locs = set()
                        dup_locs = set()
                        for u in locs:
                            if u in seen_locs:
                                dup_locs.add(u)
                            seen_locs.add(u)
                        sitemap["duplicate_locs"] = sorted(dup_locs)
                        if dup_locs:
                            flag("warn", "sitemap-duplicate-loc",
                                 f"duplicate <loc> entries in sitemap.xml: {sitemap['duplicate_locs']}")
                        hosts = sorted({urlparse(u).hostname or "" for u in locs} - {""})
                        sitemap["hosts"] = hosts
                        if not locs:
                            flag("warn", "sitemap-empty", "sitemap.xml contains no <loc> entries")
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
                            if locs and not out["is_noindex"] and not out["is_redirect"] and chost in hosts:
                                if canonical not in seen_locs:
                                    flag("warn", "sitemap-canonical-mismatch",
                                         f"root canonical ({canonical}) not found verbatim in sitemap.xml")
                        if len(locs) > 50000:
                            flag("warn", "sitemap-too-large",
                                 f"{len(locs)} URLs; one file holds 50,000 max, use a sitemap index")
                        if root_tag == "urlset" and locs and _is_absolute(canonical):
                            parsed_c = urlparse(canonical)
                            origin = f"{parsed_c.scheme}://{parsed_c.netloc}"
                            for rel, sub_data in subpage_meta:
                                sub_can = sub_data["canonical"]
                                if rel.endswith("/index.html"):
                                    derived = f"{origin}/{rel[:-len('index.html')]}"
                                    alt = derived.rstrip("/")
                                else:
                                    derived = f"{origin}/{rel}"
                                    alt = derived
                                candidates = {derived, alt}
                                if sub_can and _is_absolute(sub_can):
                                    candidates.add(sub_can)
                                if sub_data["is_noindex"]:
                                    matched = sorted(c for c in candidates if c in seen_locs)
                                    if matched:
                                        flags.append({
                                            "level": "defect",
                                            "code": "noindex-in-sitemap",
                                            "page": rel,
                                            "detail": f"[{rel}] noindex page is listed in sitemap.xml: {matched}",
                                        })
                                elif not sub_data["is_redirect"]:
                                    expected = sub_can if (sub_can and _is_absolute(sub_can)) else derived
                                    if expected not in seen_locs and not (not sub_can and alt in seen_locs):
                                        flags.append({
                                            "level": "warn",
                                            "code": "sitemap-missing-page",
                                            "page": rel,
                                            "detail": f"[{rel}] indexable subpage missing from sitemap.xml: {expected}",
                                        })
    out["sitemap"] = sitemap
    if not sitemap["present"]:
        flag("warn", "sitemap-missing", "no sitemap.xml in the build output")

    out["flags"] = sorted(flags, key=lambda f: (f["level"] != "defect", f["code"], f.get("page", "")))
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
