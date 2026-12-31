#!/usr/bin/env python3
"""AEO and llms.txt signal extraction for a built site directory.

Reads <site>/index.html (plus indexable subpages), optional llms.txt,
llms-full.txt, and robots.txt, and prints a JSON report: llms.txt structure
and link hygiene, AI-crawler robots.txt policy matrix, raw-HTML extractability,
entity/provenance JSON-LD signals, and a `flags` list (defects, warns, gaps).
Never edits anything and never touches the network; live probes are a
separate step of the skill.

Exit codes: 0 no defects, 1 at least one defect, 2 usage or read error.

Usage: python3 audit_aeo.py <site-dir>
"""

import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

LLMS_WARN_BYTES = 50 * 1024
RAW_WORD_WARN = 50

PLACEHOLDER_LABELS = ("example",)
PLACEHOLDER_SUFFIXES = (".test", ".localhost", ".invalid")
PLACEHOLDER_HOSTS = ("localhost", "127.0.0.1")
SKIP_SUBPAGES = {"404.html", "404/index.html"}

AI_BOTS = (
    ("GPTBot", "training"),
    ("ClaudeBot", "training"),
    ("CCBot", "training"),
    ("Bytespider", "training"),
    ("meta-externalagent", "training"),
    ("Google-Extended", "control_token"),
    ("Applebot-Extended", "control_token"),
    ("OAI-SearchBot", "search"),
    ("Claude-SearchBot", "search"),
    ("PerplexityBot", "search"),
    ("ChatGPT-User", "user_fetch"),
    ("Claude-User", "user_fetch"),
    ("Perplexity-User", "user_fetch"),
    ("meta-externalfetcher", "user_fetch"),
)

MD_LINK_RE = re.compile(r"^\s*[-*+]\s+\[([^\]]+)\]\(([^)\s]+)(?:\s+[\"'][^\"']*[\"'])?\)(?:\s*:\s*(.*))?\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
CONTENT_SIGNAL_RE = re.compile(r"(?im)^\s*(?:#\s*)?content-signal\s*:")


def _is_placeholder_url(raw_url):
    parsed = urlparse(raw_url)
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host:
        return False
    if host in PLACEHOLDER_HOSTS:
        return True
    if any(host.endswith(suf) for suf in PLACEHOLDER_SUFFIXES):
        return True
    labels = host.split(".")
    if len(labels) >= 2 and labels[-2] in PLACEHOLDER_LABELS:
        return True
    if labels[-1] in PLACEHOLDER_LABELS:
        return True
    return False


def _looks_like_html(text):
    head = text.lstrip()[:512].lower()
    return (
        head.startswith("<!doctype html")
        or head.startswith("<html")
        or "<head" in head
        or "<body" in head
    )


def _norm_host(raw_url):
    parsed = urlparse(raw_url)
    return (parsed.hostname or "").lower().rstrip(".")


def _parse_llms_markdown(text):
    h1s = []
    h2_sections = []
    has_blockquote = False
    links = []
    in_fence = False
    seen_first_h1 = False
    after_h1_before_h2 = False

    for raw_line in text.splitlines():
        if FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        stripped = raw_line.strip()
        hm = HEADING_RE.match(raw_line)
        if hm:
            level = len(hm.group(1))
            title = hm.group(2).strip()
            if level == 1:
                h1s.append(title)
                if not seen_first_h1:
                    seen_first_h1 = True
                    after_h1_before_h2 = True
            elif level == 2:
                h2_sections.append(title)
                after_h1_before_h2 = False
            continue

        if after_h1_before_h2 and stripped.startswith(">"):
            has_blockquote = True

        lm = MD_LINK_RE.match(raw_line)
        if lm:
            links.append({
                "text": lm.group(1).strip(),
                "url": lm.group(2).strip(),
                "desc": (lm.group(3) or "").strip(),
            })

    return {
        "h1s": h1s,
        "has_blockquote": has_blockquote,
        "h2_sections": h2_sections,
        "links": links,
    }


def _resolve_local_target(site_dir, url_path):
    clean = url_path.split("#", 1)[0].split("?", 1)[0]
    rel = clean.lstrip("/")
    root_abs = os.path.realpath(site_dir)
    if not rel:
        candidate = os.path.realpath(os.path.join(root_abs, "index.html"))
        return os.path.isfile(candidate)

    target = os.path.realpath(os.path.join(root_abs, rel))
    if target != root_abs and not target.startswith(root_abs + os.sep):
        return False
    if os.path.isfile(target):
        return True
    if os.path.isfile(os.path.join(target, "index.html")):
        return True
    if not rel.endswith("/") and os.path.isfile(target + ".html"):
        return True
    return False


def _headers_sets_utf8(site_dir, filename):
    headers_path = os.path.join(site_dir, "_headers")
    if not os.path.isfile(headers_path):
        return False
    with open(headers_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    target = f"/{filename}".lower()
    in_section = False
    for raw_line in text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if not raw_line[0].isspace():
            in_section = raw_line.strip().lower() == target
            continue
        if in_section:
            line = raw_line.strip().lower()
            if line.startswith("content-type:") and "charset=utf-8" in line:
                return True
    return False


def _audit_llms_file(site_dir, filename, canonical_host, flags, is_full=False):
    path = os.path.join(site_dir, filename)
    code_prefix = "llms-full" if is_full else "llms"
    if not os.path.isfile(path):
        flags.append({
            "level": "gap",
            "code": f"{code_prefix}-missing",
            "detail": f"no {filename} in the build output (optional; Google Search ignores it)",
        })
        return {"present": False}

    with open(path, "rb") as f:
        raw_bytes = f.read()
    text = raw_bytes.decode("utf-8", errors="replace")
    is_html = _looks_like_html(text)
    if is_html:
        flags.append({
            "level": "defect",
            "code": f"{code_prefix}-is-html",
            "detail": f"{filename} serves HTML (SPA fallback or wrong file); agents need plain-text Markdown",
        })
        return {
            "present": True,
            "html": True,
            "size_bytes": len(raw_bytes),
        }

    parsed = _parse_llms_markdown(text)
    h1s = parsed["h1s"]
    links = parsed["links"]
    placeholder_links = []
    relative_links = []
    host_mismatch_links = []
    broken_local_links = []
    seen_urls = {}
    duplicate_links = []
    no_desc_count = 0

    for item in links:
        url = item["url"]
        if url.startswith(("mailto:", "tel:", "#")):
            continue
        if not is_full and not item["desc"]:
            no_desc_count += 1
        seen_urls[url] = seen_urls.get(url, 0) + 1
        if _is_placeholder_url(url):
            placeholder_links.append(url)
            continue

        u = urlparse(url)
        if not u.scheme and not u.netloc:
            relative_links.append(url)
            if not _resolve_local_target(site_dir, url):
                broken_local_links.append(url)
        elif u.scheme in ("http", "https"):
            link_host = (u.hostname or "").lower().rstrip(".")
            if canonical_host and link_host and link_host != canonical_host:
                host_mismatch_links.append(url)
            elif canonical_host and link_host == canonical_host:
                if not _resolve_local_target(site_dir, u.path or "/"):
                    broken_local_links.append(url)

    duplicate_links = sorted(u for u, c in seen_urls.items() if c > 1)

    if len(h1s) == 0:
        flags.append({
            "level": "warn",
            "code": f"{code_prefix}-missing-h1",
            "detail": f"{filename} has no H1 heading (llmstxt.org requires one H1)",
        })
    elif len(h1s) > 1 and not is_full:
        flags.append({
            "level": "warn",
            "code": f"{code_prefix}-multiple-h1",
            "detail": f"{filename} has {len(h1s)} H1 headings (llmstxt.org specifies one H1)",
        })

    if not is_full:
        if not parsed["has_blockquote"]:
            flags.append({
                "level": "warn",
                "code": "llms-missing-blockquote",
                "detail": "llms.txt has no blockquote summary (>) after the H1",
            })
        if len(raw_bytes) > LLMS_WARN_BYTES:
            flags.append({
                "level": "warn",
                "code": "llms-too-large",
                "detail": f"llms.txt is {len(raw_bytes)} bytes (>{LLMS_WARN_BYTES}); move bulk content to llms-full.txt",
            })
        if relative_links:
            flags.append({
                "level": "warn",
                "code": "llms-relative-links",
                "detail": f"llms.txt has {len(relative_links)} relative link(s); prefer absolute canonical URLs",
            })
        if duplicate_links:
            flags.append({
                "level": "warn",
                "code": "llms-duplicate-links",
                "detail": f"llms.txt repeats {len(duplicate_links)} link(s)",
            })
        if links and no_desc_count == len(links):
            flags.append({
                "level": "warn",
                "code": "llms-links-missing-desc",
                "detail": "llms.txt bullet links have no ': description' text",
            })

    if placeholder_links:
        flags.append({
            "level": "defect",
            "code": f"{code_prefix}-placeholder-url",
            "detail": f"{filename} contains placeholder URL(s): {', '.join(placeholder_links[:5])}",
        })
    if broken_local_links and not is_full:
        flags.append({
            "level": "defect",
            "code": "llms-broken-local-link",
            "detail": f"llms.txt points to missing local file(s): {', '.join(broken_local_links[:5])}",
        })

    has_non_ascii = any(b > 127 for b in raw_bytes)
    headers_utf8 = _headers_sets_utf8(site_dir, filename)
    if has_non_ascii and not headers_utf8:
        flags.append({
            "level": "warn",
            "code": f"{code_prefix}-missing-charset",
            "detail": f"{filename} contains non-ASCII bytes and _headers does not set Content-Type charset=utf-8 (bare text/plain causes browser mojibake)",
        })

    info = {
        "present": True,
        "html": False,
        "size_bytes": len(raw_bytes),
        "line_count": len(text.splitlines()),
        "h1_count": len(h1s),
        "h1_text": h1s[0] if h1s else None,
        "has_non_ascii": has_non_ascii,
        "headers_utf8": headers_utf8,
        "placeholder_links": placeholder_links,
    }
    if not is_full:
        info.update({
            "has_blockquote": parsed["has_blockquote"],
            "h2_sections": parsed["h2_sections"],
            "link_count": len(links),
            "relative_links": relative_links,
            "duplicate_links": duplicate_links,
            "broken_local_links": broken_local_links,
            "canonical_host_mismatch": host_mismatch_links,
        })
    return info


def _parse_robots_groups(text):
    groups = []
    current_agents = []
    current_rules = []
    in_rules = False
    has_content_signals = bool(CONTENT_SIGNAL_RE.search(text))

    for raw_line in text.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip().lower()
        val = val.strip()
        if key == "user-agent":
            if in_rules and current_agents:
                groups.append((current_agents, current_rules))
                current_agents = []
                current_rules = []
                in_rules = False
            if val:
                current_agents.append(val.lower())
        elif key in ("allow", "disallow"):
            if current_agents:
                current_rules.append((key, val))
                in_rules = True
    if current_agents:
        groups.append((current_agents, current_rules))
    return groups, has_content_signals


def _evaluate_root_rule(rules):
    if not rules:
        return "unspecified"
    best_len = -1
    best_action = None
    for action, path in rules:
        if action == "disallow" and path == "":
            continue
        if path == "/" or path == "/*":
            match_len = 1
        elif path == "":
            continue
        else:
            continue
        if match_len > best_len or (match_len == best_len and action == "allow"):
            best_len = match_len
            best_action = action
    if best_action is None:
        return "allow"
    return best_action


def _audit_robots(site_dir, flags):
    path = os.path.join(site_dir, "robots.txt")
    if not os.path.isfile(path):
        flags.append({
            "level": "warn",
            "code": "robots-missing",
            "detail": "no robots.txt in the build output",
        })
        return {"present": False, "ai_bots": {}}

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    if _looks_like_html(text):
        flags.append({
            "level": "defect",
            "code": "robots-is-html",
            "detail": "robots.txt serves HTML (SPA fallback or wrong file); crawlers need text",
        })
        return {"present": True, "html": True, "ai_bots": {}}

    groups, has_content_signals = _parse_robots_groups(text)
    has_user_agent = bool(groups)
    if not has_user_agent:
        flags.append({
            "level": "warn",
            "code": "robots-no-user-agent",
            "detail": "robots.txt has no User-agent: directive (e.g. bare Content Signals comment block)",
        })

    by_agent = {}
    for agents, rules in groups:
        for agent in agents:
            by_agent.setdefault(agent, []).extend(rules)

    default_rules = by_agent.get("*", [])
    default_root = _evaluate_root_rule(default_rules) if "*" in by_agent else "unspecified"
    disallow_all_default = default_root == "disallow"

    ai_bots = {}
    for bot_name, category in AI_BOTS:
        key = bot_name.lower()
        if key in by_agent:
            rule = _evaluate_root_rule(by_agent[key])
            source = "explicit"
        elif "*" in by_agent:
            rule = default_root if default_root != "unspecified" else "allow"
            source = "inherited *"
        else:
            rule = "unspecified"
            source = "none"
        ai_bots[bot_name] = {
            "category": category,
            "rule": rule,
            "source": source,
        }

    return {
        "present": True,
        "html": False,
        "has_user_agent": has_user_agent,
        "has_content_signals": has_content_signals,
        "disallow_all_default": disallow_all_default,
        "ai_bots": ai_bots,
    }


class _AeoPageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_body = False
        self.skip_depth = 0
        self.text_parts = []
        self.has_main = False
        self.has_article = False
        self.has_time_datetime = False
        self.headings = []
        self.canonicals = []
        self.robots_meta = []
        self.llms_alternate_link = None
        self.in_jsonld = False
        self.jsonld_parts = []
        self.jsonld_blocks = []

    def handle_starttag(self, tag, attrs):
        attr_map = {k: ("" if v is None else v.strip()) for k, v in attrs}
        if tag == "body":
            self.in_body = True
        elif tag in ("script", "style", "noscript", "svg", "template"):
            if tag == "script":
                stype = attr_map.get("type", "").split(";", 1)[0].strip().lower()
                if stype == "application/ld+json":
                    self.in_jsonld = True
                    self.jsonld_parts = []
            if self.in_body:
                self.skip_depth += 1
        elif tag == "meta" and not self.in_body:
            name = attr_map.get("name", "").lower()
            content = attr_map.get("content")
            if name in ("robots", "googlebot") and content is not None:
                self.robots_meta.append(content.lower())
        elif tag == "link" and not self.in_body:
            rel_tokens = attr_map.get("rel", "").lower().split()
            if "canonical" in rel_tokens and attr_map.get("href"):
                self.canonicals.append(attr_map["href"])
            if "alternate" in rel_tokens and attr_map.get("type", "").lower().startswith("text/markdown"):
                if attr_map.get("href"):
                    self.llms_alternate_link = attr_map["href"]
        elif self.in_body and self.skip_depth == 0:
            if tag == "main":
                self.has_main = True
            elif tag == "article":
                self.has_article = True
            elif tag == "time" and attr_map.get("datetime"):
                self.has_time_datetime = True
            elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
                self.headings.append(int(tag[1]))

    def handle_endtag(self, tag):
        if tag == "script" and self.in_jsonld:
            self.jsonld_blocks.append("".join(self.jsonld_parts).strip())
            self.in_jsonld = False
            self.jsonld_parts = []
        if self.in_body and tag in ("script", "style", "noscript", "svg", "template") and self.skip_depth > 0:
            self.skip_depth -= 1

    def handle_data(self, data):
        if self.in_jsonld:
            self.jsonld_parts.append(data)
        if self.in_body and self.skip_depth == 0:
            stripped = data.strip()
            if stripped:
                self.text_parts.append(stripped)


def _walk_jsonld(node, out_types, props):
    if isinstance(node, list):
        for item in node:
            _walk_jsonld(item, out_types, props)
    elif isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            out_types.append(t)
        elif isinstance(t, list):
            out_types.extend(str(x) for x in t)
        for key in ("sameAs", "author", "datePublished", "dateModified"):
            if key in node and node[key]:
                props[key] = True
        for key in ("url", "sameAs"):
            val = node.get(key)
            if isinstance(val, str) and _is_placeholder_url(val):
                props["placeholder_urls"].append(val)
            elif isinstance(val, list):
                for item in val:
                    if isinstance(item, str) and _is_placeholder_url(item):
                        props["placeholder_urls"].append(item)
        if "@graph" in node:
            _walk_jsonld(node["@graph"], out_types, props)


def _audit_page(html_path, rel_name, flags, is_root=False):
    with open(html_path, "r", encoding="utf-8", errors="replace") as f:
        text = f.read()
    parser = _AeoPageParser()
    parser.feed(text)

    noindex = any("noindex" in val or val.strip() == "none" for val in parser.robots_meta)
    words = re.findall(r"\S+", " ".join(parser.text_parts))
    word_count = len(words)
    h1_count = sum(1 for h in parser.headings if h == 1)

    heading_skips = []
    prev = None
    for lvl in parser.headings:
        if prev is not None and lvl > prev + 1:
            heading_skips.append(f"h{prev}->h{lvl}")
        prev = lvl

    jsonld_types = []
    jsonld_invalid = 0
    props = {
        "sameAs": False,
        "author": False,
        "datePublished": False,
        "dateModified": False,
        "placeholder_urls": [],
    }
    for block in parser.jsonld_blocks:
        if not block:
            continue
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            jsonld_invalid += 1
            continue
        _walk_jsonld(data, jsonld_types, props)

    def flag(level, code, detail):
        entry = {"level": level, "code": code, "detail": detail}
        if not is_root:
            entry["page"] = rel_name
        flags.append(entry)

    canonical = parser.canonicals[0] if parser.canonicals else None
    if not noindex:
        if is_root and word_count == 0:
            flag("defect", "empty-raw-html", "root page has no visible text in raw HTML (likely client-JS-only shell)")
        elif is_root and word_count < RAW_WORD_WARN:
            flag("warn", "thin-raw-html", f"root page has only {word_count} word(s) in raw HTML (threshold {RAW_WORD_WARN})")
        if not parser.has_main:
            flag("warn", "missing-main-landmark", "page has no <main> landmark")
        if h1_count == 0:
            flag("warn", "missing-h1", "page has no <h1> heading")
        elif h1_count > 1:
            flag("warn", "multiple-h1", f"page has {h1_count} <h1> headings")
        if heading_skips:
            flag("warn", "heading-level-skip", f"skipped heading level(s): {', '.join(heading_skips[:5])}")
        if is_root and not jsonld_types:
            flag("gap", "jsonld-missing", "no JSON-LD entity markup on root page")
        elif is_root and not props["sameAs"] and ("Organization" in jsonld_types or "Person" in jsonld_types):
            flag("gap", "jsonld-no-same-as", "Organization/Person JSON-LD has no sameAs links")

    if jsonld_invalid:
        flag("defect", "jsonld-invalid", f"{jsonld_invalid} JSON-LD block(s) failed to parse")
    if props["placeholder_urls"]:
        flag("defect", "jsonld-placeholder-url", f"JSON-LD contains placeholder URL(s): {', '.join(props['placeholder_urls'][:5])}")

    return {
        "page": rel_name,
        "canonical": canonical,
        "noindex": noindex,
        "raw_word_count": word_count,
        "has_main": parser.has_main,
        "has_article": parser.has_article,
        "h1_count": h1_count,
        "heading_skips": heading_skips,
        "has_time_datetime": parser.has_time_datetime,
        "jsonld_types": jsonld_types,
        "jsonld_invalid": jsonld_invalid,
        "has_same_as": props["sameAs"],
        "has_author": props["author"],
        "has_date_published": props["datePublished"],
        "has_date_modified": props["dateModified"],
        "llms_alternate_link": parser.llms_alternate_link,
    }


def _find_subpages(site_dir):
    found = []
    for dp, dns, fns in os.walk(site_dir):
        dns.sort()
        for fn in sorted(fns):
            if not fn.endswith(".html"):
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, site_dir).replace(os.sep, "/")
            if rel == "index.html" or rel in SKIP_SUBPAGES:
                continue
            found.append((rel, full))
    return found


def audit(site_dir):
    index_path = os.path.join(site_dir, "index.html")
    if not os.path.isfile(index_path):
        raise FileNotFoundError(f"missing {index_path}")

    flags = []
    root_page = _audit_page(index_path, "index.html", flags, is_root=True)
    canonical_host = _norm_host(root_page["canonical"]) if root_page["canonical"] else None

    llms = _audit_llms_file(site_dir, "llms.txt", canonical_host, flags, is_full=False)
    llms_full = _audit_llms_file(site_dir, "llms-full.txt", canonical_host, flags, is_full=True)
    robots = _audit_robots(site_dir, flags)

    subpages = []
    for rel, full in _find_subpages(site_dir):
        subpages.append(_audit_page(full, rel, flags, is_root=False))

    order = {"defect": 0, "warn": 1, "gap": 2}
    flags.sort(key=lambda f: (order.get(f["level"], 9), f["code"]))
    counts = {"defect": 0, "warn": 0, "gap": 0}
    for f in flags:
        counts[f["level"]] = counts.get(f["level"], 0) + 1

    return {
        "site_dir": os.path.abspath(site_dir),
        "canonical_host": canonical_host,
        "llms": llms,
        "llms_full": llms_full,
        "robots": robots,
        "root": root_page,
        "pages": subpages,
        "flags": flags,
        "flag_counts": counts,
    }


def main(argv):
    if len(argv) != 2:
        sys.stderr.write("usage: audit_aeo.py <site-dir>\n")
        return 2
    site_dir = argv[1]
    if not os.path.isdir(site_dir):
        sys.stderr.write(f"error: not a directory: {site_dir}\n")
        return 2
    try:
        report = audit(site_dir)
    except OSError as exc:
        sys.stderr.write(f"error: {exc}\n")
        return 2
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 1 if report["flag_counts"]["defect"] > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
