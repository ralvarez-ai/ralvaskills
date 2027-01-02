#!/usr/bin/env python3
"""Tests for scripts/audit_seo.py against small fixture sites.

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
SCRIPT = os.path.join(HERE, "..", "scripts", "audit_seo.py")
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import audit_seo  # noqa: E402

GOOD_HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Acme Widgets - durable goods for harsh sites</title>
<meta name="description" content="Acme builds widgets that survive salt, sand and twenty winters.">
<link rel="canonical" href="https://acme.dev/">
<meta property="og:title" content="Acme Widgets">
<meta property="og:type" content="website">
<meta property="og:url" content="https://acme.dev/">
<meta property="og:image" content="https://acme.dev/og.png">
<meta property="og:image:alt" content="Acme widget in the snow">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="https://acme.dev/og.png">
<script type="application/ld+json">{"@context": "https://schema.org", "@type": "Organization", "name": "Acme"}</script>
</head>
<body>
<h1>Widgets for harsh sites</h1>
<img src="widget.png" alt="A widget in the snow">
</body>
</html>
"""

GOOD_ROBOTS = "User-agent: *\nAllow: /\n\nSitemap: https://acme.dev/sitemap.xml\n"

GOOD_SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>https://acme.dev/</loc></url>
</urlset>
"""


def make_site(head=GOOD_HEAD, robots=GOOD_ROBOTS, sitemap=GOOD_SITEMAP):
    tmp = tempfile.mkdtemp(prefix="seo-audit-test-")
    with open(os.path.join(tmp, "index.html"), "w", encoding="utf-8") as f:
        f.write(head)
    if robots is not None:
        with open(os.path.join(tmp, "robots.txt"), "w", encoding="utf-8") as f:
            f.write(robots)
    if sitemap is not None:
        with open(os.path.join(tmp, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(sitemap)
    return tmp


def codes(report):
    return {f["code"] for f in report["flags"]}


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.dirs = []

    def tearDown(self):
        for d in self.dirs:
            shutil.rmtree(d, ignore_errors=True)

    def site(self, **kwargs):
        d = make_site(**kwargs)
        self.dirs.append(d)
        return d

    def test_clean_site_has_no_flags(self):
        report = audit_seo.audit(self.site())
        self.assertEqual(report["flags"], [])
        self.assertEqual(report["jsonld_types"], ["Organization"])

    def test_placeholder_urls_are_defects(self):
        head = GOOD_HEAD.replace("https://acme.dev/", "https://widgets.example/")
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("canonical-placeholder", codes(report))
        self.assertIn("og-url-placeholder", codes(report))
        self.assertIn("og-image-placeholder", codes(report))
        self.assertTrue(report["flag_counts"]["defect"] >= 3)

    def test_relative_canonical_is_defect(self):
        head = GOOD_HEAD.replace(
            '<link rel="canonical" href="https://acme.dev/">',
            '<link rel="canonical" href="/widgets/">')
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("canonical-relative", codes(report))

    def test_og_dimensions_without_image_is_defect(self):
        head = GOOD_HEAD.replace(
            '<meta property="og:image" content="https://acme.dev/og.png">\n', "")
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("og-image-dimensions-without-image", codes(report))
        self.assertIn("og-missing:og:image", codes(report))

    def test_missing_required_og_properties_warn(self):
        head = GOOD_HEAD.replace(
            '<meta property="og:type" content="website">\n', "").replace(
            '<meta property="og:url" content="https://acme.dev/">\n', "")
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("og-missing:og:type", codes(report))
        self.assertIn("og-missing:og:url", codes(report))

    def test_h1_joined_elements_and_run_on(self):
        joined = ('<h1><span>Say what</span><span>you lifted.</span></h1>')
        report = audit_seo.audit(self.site(
            head=GOOD_HEAD.replace("<h1>Widgets for harsh sites</h1>", joined)))
        self.assertIn("h1-joined-elements", codes(report))
        self.assertNotIn("h1-run-on", codes(report))

        runon = '<h1><span>asks</span><span>.You</span></h1>'
        report = audit_seo.audit(self.site(
            head=GOOD_HEAD.replace("<h1>Widgets for harsh sites</h1>", runon)))
        self.assertIn("h1-joined-elements", codes(report))
        self.assertIn("h1-run-on", codes(report))

    def test_h1_with_space_between_spans_is_clean(self):
        spaced = '<h1><span>Say what</span> <span>you lifted.</span></h1>'
        report = audit_seo.audit(self.site(
            head=GOOD_HEAD.replace("<h1>Widgets for harsh sites</h1>", spaced)))
        self.assertNotIn("h1-joined-elements", codes(report))
        self.assertNotIn("h1-run-on", codes(report))

    def test_h1_camelcase_brand_is_not_run_on(self):
        camel = ('<h1 id="h1">Your app decides when. '
                 '<span>ExampleApp makes it arrive.</span></h1>')
        report = audit_seo.audit(self.site(
            head=GOOD_HEAD.replace("<h1>Widgets for harsh sites</h1>", camel)))
        self.assertNotIn("h1-joined-elements", codes(report))
        self.assertNotIn("h1-run-on", codes(report))

    def test_missing_alt_warns(self):
        head = GOOD_HEAD.replace('alt="A widget in the snow"', "")
        report = audit_seo.audit(self.site(head=head))
        self.assertEqual(report["img_missing_alt"], 1)
        self.assertIn("img-missing-alt:1", codes(report))

    def test_robots_html_fallback_is_defect(self):
        report = audit_seo.audit(self.site(robots="<!doctype html><html><body>app</body></html>\n"))
        self.assertIn("robots-html", codes(report))

    def test_missing_robots_and_sitemap_warn(self):
        report = audit_seo.audit(self.site(robots=None, sitemap=None))
        self.assertIn("robots-missing", codes(report))
        self.assertIn("sitemap-missing", codes(report))
        self.assertNotIn("robots-no-sitemap-line", codes(report))

    def test_robots_without_sitemap_line_warns(self):
        report = audit_seo.audit(self.site(robots="User-agent: *\nAllow: /\n"))
        self.assertIn("robots-no-sitemap-line", codes(report))

    def test_invalid_jsonld_is_defect(self):
        head = GOOD_HEAD.replace(
            '{"@context": "https://schema.org", "@type": "Organization", "name": "Acme"}',
            "{not json")
        report = audit_seo.audit(self.site(head=head))
        self.assertEqual(report["jsonld_invalid"], 1)
        self.assertIn("jsonld-invalid[0]", codes(report))

    def test_sitemap_relative_and_host_mismatch_warn(self):
        sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset>\n'
                   '<url><loc>https://other.dev/</loc></url>\n'
                   '<url><loc>/relative</loc></url>\n</urlset>\n')
        report = audit_seo.audit(self.site(sitemap=sitemap))
        self.assertIn("sitemap-relative:1", codes(report))
        self.assertIn("sitemap-host-mismatch", codes(report))

    def test_long_title_and_description_warn(self):
        head = GOOD_HEAD.replace(
            "<title>Acme Widgets - durable goods for harsh sites</title>",
            f"<title>{'A' * 70}</title>").replace(
            'content="Acme builds widgets that survive salt, sand and twenty winters."',
            f'content="{"B" * 200}"')
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("title-long", codes(report))
        self.assertIn("description-long", codes(report))

    def test_missing_index_returns_none(self):
        empty = tempfile.mkdtemp(prefix="seo-audit-empty-")
        self.dirs.append(empty)
        self.assertIsNone(audit_seo.audit(empty))

    def test_minified_reordered_html_and_svg_title_and_data_alt(self):
        html = (
            "<!doctype html><html lang=en><head>"
            "<meta charset=utf-8><meta name=viewport content='width=device-width'>"
            "<meta content='Minified desc' name=DESCRIPTION>"
            "<link href='https://acme.dev/' rel='canonical'>"
            "<meta property='og:title' content='Acme'>"
            "<meta property='og:type' content='website'>"
            "<meta property='og:url' content='https://acme.dev/'>"
            "<meta property='og:image' content='https://acme.dev/og.png'>"
            "<meta property='og:image:alt' content='Acme'>"
            "<meta name='twitter:card' content='summary_large_image'>"
            "<script type='application/ld+json'>{\"@context\":\"https://schema.org\",\"@graph\":[{\"@type\":\"Organization\"},{\"@type\":\"WebSite\"}]}</script>"
            "</head><body><h1>Widgets</h1><svg><title>Icon</title></svg>"
            "<img src='a.png' data-alt='not alt'></body></html>"
        )
        report = audit_seo.audit(self.site(head=html))
        self.assertEqual(report["lang"], "en")
        self.assertEqual(report["canonical"], "https://acme.dev/")
        self.assertEqual(report["description"], "Minified desc")
        self.assertIsNone(report["title"])
        self.assertIn("title-missing", codes(report))
        self.assertEqual(report["img_missing_alt"], 1)
        self.assertEqual(report["jsonld_types"], ["Organization", "WebSite"])

    def test_indexing_blockers_relative_og_drift_and_sitemap_validation(self):
        head = (
            GOOD_HEAD
            .replace("</head>", '<meta name="robots" content="noindex, follow"></head>')
            .replace('content="https://acme.dev/og.png"', 'content="/og.png"')
            .replace(
                '<meta property="og:url" content="https://acme.dev/">',
                '<meta property="og:url" content="https://acme.dev/other/">',
            )
            .replace('<meta property="og:image:alt" content="Acme widget in the snow">\n', "")
        )
        robots = "User-agent: *\nDisallow: /\n\nSitemap: https://acme.dev/sitemap.xml\n"
        report = audit_seo.audit(self.site(
            head=head, robots=robots,
            sitemap="<!doctype html><html><body>spa</body></html>\n",
        ))
        found = codes(report)
        self.assertIn("robots-noindex", found)
        self.assertIn("robots-disallow-all", found)
        self.assertIn("og-image-relative", found)
        self.assertIn("og-image-alt-missing", found)
        self.assertIn("og-url-canonical-mismatch", found)
        self.assertIn("sitemap-html", found)

    def test_empty_and_invalid_sitemap_and_subpages(self):
        empty_sm = '<?xml version="1.0"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"></urlset>'
        self.assertIn("sitemap-empty", codes(audit_seo.audit(self.site(sitemap=empty_sm))))
        self.assertIn("sitemap-invalid", codes(audit_seo.audit(self.site(sitemap="<broken"))))

        d = self.site()
        os.makedirs(os.path.join(d, "about"), exist_ok=True)
        with open(os.path.join(d, "about", "index.html"), "w", encoding="utf-8") as f:
            f.write("<html><head></head><body><h1>About</h1></body></html>")
        with open(os.path.join(d, "404.html"), "w", encoding="utf-8") as f:
            f.write('<html><head><meta name="robots" content="noindex"></head><body><h1>404</h1></body></html>')
        report = audit_seo.audit(d)
        self.assertEqual([p["path"] for p in report["pages"]], ["about/index.html"])
        self.assertTrue(any(fl.get("page") == "about/index.html" and fl["code"] == "title-missing" for fl in report["flags"]))
        self.assertTrue(any(fl.get("page") == "about/index.html" and fl["code"] == "sitemap-missing-page" for fl in report["flags"]))

    def test_duplicate_og_image_and_host_mismatch(self):
        head = GOOD_HEAD.replace(
            '<meta property="og:image" content="https://acme.dev/og.png">',
            '<meta property="og:image" content="https://old.acme.dev/og.png">\n'
            '<meta property="og:image" content="https://acme.dev/og.png">',
        )
        report = audit_seo.audit(self.site(head=head))
        found = {f["code"]: f["level"] for f in report["flags"]}
        self.assertEqual(found.get("og-image-duplicate"), "defect")
        self.assertEqual(found.get("og-image-host-mismatch"), "warn")

        identical = GOOD_HEAD.replace(
            '<meta property="og:image" content="https://acme.dev/og.png">',
            '<meta property="og:image" content="https://acme.dev/og.png">\n'
            '<meta property="og:image" content="https://acme.dev/og.png">',
        )
        report2 = audit_seo.audit(self.site(head=identical))
        self.assertEqual({f["code"]: f["level"] for f in report2["flags"]}.get("og-image-duplicate"), "warn")

    def test_twitter_image_missing_warns_for_large_card(self):
        head = GOOD_HEAD.replace('<meta name="twitter:image" content="https://acme.dev/og.png">\n', "")
        report = audit_seo.audit(self.site(head=head))
        self.assertIn("twitter-image-missing", codes(report))

    def test_robots_content_signals_and_sitemap_host(self):
        robots = "# content signals comment only\nSitemap: https://other.dev/sitemap.xml\n"
        report = audit_seo.audit(self.site(robots=robots))
        found = codes(report)
        self.assertIn("robots-no-user-agent", found)
        self.assertIn("robots-sitemap-host-mismatch", found)

    def test_sitemap_duplicates_and_canonical_mismatch(self):
        sitemap = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            '<url><loc>https://acme.dev</loc></url>\n'
            '<url><loc>https://acme.dev</loc></url>\n'
            '</urlset>\n'
        )
        report = audit_seo.audit(self.site(sitemap=sitemap))
        found = codes(report)
        self.assertIn("sitemap-duplicate-loc", found)
        self.assertIn("sitemap-canonical-mismatch", found)

    def test_noindex_subpage_and_redirect_stub(self):
        d = self.site()
        os.makedirs(os.path.join(d, "play"), exist_ok=True)
        with open(os.path.join(d, "play", "index.html"), "w", encoding="utf-8") as f:
            f.write('<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width"><title>Play</title><meta name="robots" content="noindex"></head><body></body></html>')
        os.makedirs(os.path.join(d, "old"), exist_ok=True)
        with open(os.path.join(d, "old", "index.html"), "w", encoding="utf-8") as f:
            f.write('<!doctype html><html lang="en"><head><title>Moved</title><link rel="canonical" href="/new/"><meta http-equiv="refresh" content="0;url=/new/"></head><body></body></html>')
        os.makedirs(os.path.join(d, "bad"), exist_ok=True)
        with open(os.path.join(d, "bad", "index.html"), "w", encoding="utf-8") as f:
            f.write('<!doctype html><html lang="en"><head><meta name="viewport" content="width=device-width"><title>Bad</title><meta name="robots" content="noindex"><link rel="canonical" href="https://acme.dev/bad/"></head><body></body></html>')
        sitemap = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            '<url><loc>https://acme.dev/</loc></url>\n'
            '<url><loc>https://acme.dev/bad/</loc></url>\n'
            '</urlset>\n'
        )
        with open(os.path.join(d, "sitemap.xml"), "w", encoding="utf-8") as f:
            f.write(sitemap)
        report = audit_seo.audit(d)
        play_codes = {f["code"] for f in report["flags"] if f.get("page") == "play/index.html"}
        self.assertEqual(play_codes, set())
        old_codes = {f["code"] for f in report["flags"] if f.get("page") == "old/index.html"}
        self.assertEqual(old_codes, {"redirect-meta-refresh", "canonical-relative"})
        bad_codes = {f["code"] for f in report["flags"] if f.get("page") == "bad/index.html"}
        self.assertIn("noindex-has-canonical", bad_codes)
        self.assertIn("noindex-in-sitemap", bad_codes)


class ExitCodeTest(unittest.TestCase):
    def setUp(self):
        self.dir = make_site()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def run_script(self, *args):
        return subprocess.run(
            [sys.executable, SCRIPT, *args],
            capture_output=True, text=True, timeout=30)

    def test_clean_site_exits_zero(self):
        proc = self.run_script(self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('"flag_counts"', proc.stdout)

    def test_defect_site_exits_one(self):
        head = GOOD_HEAD.replace("https://acme.dev/", "https://x.example/")
        with open(os.path.join(self.dir, "index.html"), "w", encoding="utf-8") as f:
            f.write(head)
        proc = self.run_script(self.dir)
        self.assertEqual(proc.returncode, 1, proc.stderr)

    def test_missing_dir_exits_two(self):
        proc = self.run_script("/nonexistent/dir")
        self.assertEqual(proc.returncode, 2)

    def test_no_args_exits_two(self):
        proc = self.run_script()
        self.assertEqual(proc.returncode, 2)


if __name__ == "__main__":
    unittest.main()
