#!/usr/bin/env python3
"""Tests for scripts/audit_aeo.py against small fixture sites.

No network, no third-party packages. Run with:
    python3 -m unittest discover -s tests
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "audit_aeo.py")
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import audit_aeo  # noqa: E402

GOOD_BODY_TEXT = " ".join(["durable industrial widget facts and specs"] * 12)

GOOD_HTML = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Acme Widgets</title>
<link rel="canonical" href="https://acme.dev/">
<link rel="alternate" type="text/markdown" href="https://acme.dev/llms.txt">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "Organization",
  "name": "Acme",
  "url": "https://acme.dev/",
  "sameAs": ["https://github.com/acme"],
  "dateModified": "2026-12-01"
}}
</script>
</head>
<body>
<main>
<h1>Acme Widgets</h1>
<h2>Overview</h2>
<p>{GOOD_BODY_TEXT}</p>
<time datetime="2026-12-01">December 1, 2026</time>
</main>
</body>
</html>
"""

GOOD_LLMS = """# Acme Widgets

> Acme builds weatherproof industrial widgets for cold-climate sites.

## Documentation
- [Quickstart](https://acme.dev/docs/quickstart.md): Install and configure Acme widgets
- [About](https://acme.dev/about): Company details and contact information
"""

GOOD_LLMS_FULL = """# Acme Widgets Full Documentation

> Complete reference for Acme widgets.

## Quickstart
Install and run your first widget.
"""

GOOD_ROBOTS = """User-agent: *
Allow: /

User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: OAI-SearchBot
Allow: /

Sitemap: https://acme.dev/sitemap.xml
"""


def make_site(
    html=GOOD_HTML,
    llms=GOOD_LLMS,
    llms_full=GOOD_LLMS_FULL,
    robots=GOOD_ROBOTS,
    extras=None,
):
    tmp = tempfile.mkdtemp(prefix="aeo-audit-test-")
    with open(os.path.join(tmp, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    if llms is not None:
        with open(os.path.join(tmp, "llms.txt"), "w", encoding="utf-8") as f:
            f.write(llms)
    if llms_full is not None:
        with open(os.path.join(tmp, "llms-full.txt"), "w", encoding="utf-8") as f:
            f.write(llms_full)
    if robots is not None:
        with open(os.path.join(tmp, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(robots)
    if extras is None:
        extras = {
            "docs/quickstart.md": "# Quickstart\n\nSteps.\n",
            "about/index.html": "<!doctype html><html><body><main><h1>About</h1><p>Info.</p></main></body></html>",
        }
    for rel, content in extras.items():
        full = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as f:
            f.write(content)
    return tmp


def codes(report):
    return {f["code"] for f in report["flags"]}


def by_code(report, code):
    return [f for f in report["flags"] if f["code"] == code]


class AuditAeoTest(unittest.TestCase):
    def setUp(self):
        self.dirs = []

    def tearDown(self):
        for d in self.dirs:
            shutil.rmtree(d, ignore_errors=True)

    def site(self, **kwargs):
        d = make_site(**kwargs)
        self.dirs.append(d)
        return d

    def test_clean_site(self):
        report = audit_aeo.audit(self.site())
        self.assertEqual(report["flag_counts"], {"defect": 0, "warn": 0, "gap": 0})
        self.assertEqual(report["llms"]["h1_count"], 1)
        self.assertTrue(report["llms"]["has_blockquote"])
        self.assertEqual(report["llms"]["link_count"], 2)
        self.assertEqual(report["robots"]["ai_bots"]["GPTBot"]["rule"], "disallow")
        self.assertEqual(report["robots"]["ai_bots"]["GPTBot"]["source"], "explicit")
        self.assertEqual(report["robots"]["ai_bots"]["OAI-SearchBot"]["rule"], "allow")
        self.assertEqual(report["robots"]["ai_bots"]["PerplexityBot"]["source"], "inherited *")
        self.assertEqual(report["robots"]["ai_bots"]["PerplexityBot"]["rule"], "allow")

    def test_missing_llms_is_gap_not_defect(self):
        report = audit_aeo.audit(self.site(llms=None, llms_full=None))
        self.assertEqual(report["flag_counts"]["defect"], 0)
        self.assertEqual(by_code(report, "llms-missing")[0]["level"], "gap")
        self.assertEqual(by_code(report, "llms-full-missing")[0]["level"], "gap")

    def test_llms_html_fallback_is_defect(self):
        report = audit_aeo.audit(self.site(llms="<!doctype html><html><body>SPA</body></html>"))
        self.assertIn("llms-is-html", codes(report))
        self.assertEqual(by_code(report, "llms-is-html")[0]["level"], "defect")

    def test_llms_full_html_fallback_is_defect(self):
        report = audit_aeo.audit(self.site(llms_full="<html><head></head><body>SPA</body></html>"))
        self.assertIn("llms-full-is-html", codes(report))

    def test_llms_structure_and_links(self):
        bad_llms = """# One
# Two

```markdown
# Not a heading inside fence
```

## Docs
- [Rel](/missing.md)
- [Placeholder](https://widgets.example/docs)
- [Rel](/missing.md)
"""
        report = audit_aeo.audit(self.site(llms=bad_llms))
        c = codes(report)
        self.assertIn("llms-multiple-h1", c)
        self.assertIn("llms-missing-blockquote", c)
        self.assertIn("llms-relative-links", c)
        self.assertIn("llms-duplicate-links", c)
        self.assertIn("llms-links-missing-desc", c)
        self.assertIn("llms-placeholder-url", c)
        self.assertIn("llms-broken-local-link", c)
        self.assertEqual(report["llms"]["h1_count"], 2)

    def test_llms_size_warning(self):
        huge = GOOD_LLMS + ("a" * (audit_aeo.LLMS_WARN_BYTES + 10))
        report = audit_aeo.audit(self.site(llms=huge))
        self.assertIn("llms-too-large", codes(report))

    def test_robots_bare_content_signals(self):
        robots = "# Content-Signal: search=yes, ai-train=no\n"
        report = audit_aeo.audit(self.site(robots=robots))
        self.assertIn("robots-no-user-agent", codes(report))
        self.assertTrue(report["robots"]["has_content_signals"])
        self.assertEqual(report["robots"]["ai_bots"]["GPTBot"]["rule"], "unspecified")

    def test_robots_html_fallback_is_defect(self):
        report = audit_aeo.audit(self.site(robots="<!doctype html><html><body>nope</body></html>"))
        self.assertIn("robots-is-html", codes(report))

    def test_empty_raw_html_shell_is_defect(self):
        shell = '<!doctype html><html><head><title>App</title></head><body><div id="root"></div><script src="app.js"></script></body></html>'
        report = audit_aeo.audit(self.site(html=shell))
        self.assertIn("empty-raw-html", codes(report))
        self.assertEqual(by_code(report, "empty-raw-html")[0]["level"], "defect")

    def test_heading_skip_and_invalid_jsonld(self):
        html = f"""<!doctype html><html><head>
<script type="application/ld+json">{{broken json</script>
</head><body><main><h1>Title</h1><h3>Jump</h3><p>{GOOD_BODY_TEXT}</p></main></body></html>"""
        report = audit_aeo.audit(self.site(html=html))
        c = codes(report)
        self.assertIn("heading-level-skip", c)
        self.assertIn("jsonld-invalid", c)

    def test_noindex_subpage_and_404_skipped(self):
        extras = {
            "docs/quickstart.md": "# Quickstart\n",
            "about/index.html": "<!doctype html><html><body><main><h1>About</h1></main></body></html>",
            "404.html": "<!doctype html><html><body>Not found</body></html>",
            "private/index.html": '<!doctype html><html><head><meta name="robots" content="noindex"></head><body><h1>Private</h1></body></html>',
        }
        report = audit_aeo.audit(self.site(extras=extras))
        self.assertEqual(report["flag_counts"]["defect"], 0)
        self.assertEqual(report["flag_counts"]["warn"], 0)
        page_names = [p["page"] for p in report["pages"]]
        self.assertNotIn("404.html", page_names)
        self.assertIn("private/index.html", page_names)

    def test_llms_non_ascii_requires_charset_header(self):
        accented = GOOD_LLMS.replace("Acme", "Ramón")
        no_hdr = self.site(llms=accented)
        report = audit_aeo.audit(no_hdr)
        self.assertIn("llms-missing-charset", codes(report))
        self.assertTrue(report["llms"]["has_non_ascii"])
        self.assertFalse(report["llms"]["headers_utf8"])

        with_hdr = self.site(
            llms=accented,
            extras={
                "docs/quickstart.md": "# Quickstart\n",
                "about/index.html": "<!doctype html><html><body><main><h1>About</h1></main></body></html>",
                "_headers": "/llms.txt\n  Content-Type: text/plain; charset=utf-8\n",
            },
        )
        clean_report = audit_aeo.audit(with_hdr)
        self.assertNotIn("llms-missing-charset", codes(clean_report))
        self.assertTrue(clean_report["llms"]["headers_utf8"])

    def test_cli_exit_codes(self):
        clean = self.site()
        res0 = subprocess.run([sys.executable, SCRIPT, clean], capture_output=True, text=True)
        self.assertEqual(res0.returncode, 0)

        broken = self.site(llms="<!doctype html><html></html>")
        res1 = subprocess.run([sys.executable, SCRIPT, broken], capture_output=True, text=True)
        self.assertEqual(res1.returncode, 1)

        res2 = subprocess.run([sys.executable, SCRIPT, os.path.join(clean, "nope")], capture_output=True, text=True)
        self.assertEqual(res2.returncode, 2)


if __name__ == "__main__":
    unittest.main()
