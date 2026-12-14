#!/usr/bin/env python3
"""Tests for scripts/capture.py against small local pages.

Needs Python Playwright with Chromium and Pillow; skipped when they are missing.
Run with: python3 -m unittest discover -s tests
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "capture.py")

try:
    import PIL  # noqa: F401
    import playwright  # noqa: F401

    HAVE_DEPS = True
except ImportError:
    HAVE_DEPS = False

# A 700px box on a 390px viewport. The body clips it without the page's scrollWidth showing it.
CLIPPED = """<!doctype html><html><head><meta charset="utf-8"><title>t</title>
<style>html { overflow-x: auto } body { overflow-x: clip; margin: 0 }
.wide { width: 700px; height: 40px; background: #c33 }</style></head>
<body><main><h1>Fixture</h1><div class="wide">wide</div></main></body></html>"""

CLEAN = """<!doctype html><html><head><meta charset="utf-8"><title>t</title>
<style>body { margin: 0 }</style></head>
<body><main><h1>Fixture</h1><p>short</p></main></body></html>"""

# The box is wide only when motion is allowed, so the finding depends on the reduced_motion option.
MOTION = """<!doctype html><html><head><meta charset="utf-8"><title>t</title>
<style>body { margin: 0 } .wide { width: 700px; height: 40px; background: #c33 }
@media (prefers-reduced-motion: reduce) { .wide { width: 300px } }</style></head>
<body><main><h1>Fixture</h1><div class="wide">wide</div></main></body></html>"""


@unittest.skipUnless(HAVE_DEPS, "needs Python Playwright and Pillow")
class CaptureTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def run_capture(self, html, extra="", ready="main h1"):
        """Write the page and a manifest, run the script, return its stdout."""
        site = os.path.join(self.root, "site")
        os.makedirs(site, exist_ok=True)
        with open(os.path.join(site, "index.html"), "w") as f:
            f.write(html)
        manifest = os.path.join(self.root, "app.toml")
        with open(manifest, "w") as f:
            f.write(
                textwrap.dedent(f"""\
                base = "file://{site}"
                widths = [390]
                themes = ["light"]
                {extra}

                [[routes]]
                name = "home"
                path = "/index.html"
                ready = "{ready}"
                """)
            )
        result = subprocess.run(
            [sys.executable, SCRIPT, manifest, "--out", os.path.join(self.root, "out"), "--timeout", "4000"],
            capture_output=True,
            text=True,
            timeout=170,
            check=False,
        )
        return result

    def test_clipped_overflow_is_reported_by_element_edge(self):
        result = self.run_capture(CLIPPED)
        self.assertIn("element(s) past the 390px viewport edge", result.stdout, result.stdout + result.stderr)

    def test_clean_page_has_no_findings(self):
        result = self.run_capture(CLEAN)
        self.assertIn("No findings.", result.stdout, result.stdout + result.stderr)

    def test_reduced_motion_is_the_default_and_can_be_lifted(self):
        reduced = self.run_capture(MOTION)
        self.assertIn("No findings.", reduced.stdout, reduced.stdout + reduced.stderr)
        motion = self.run_capture(MOTION, extra='reduced_motion = "no-preference"')
        self.assertIn("page is 310px too wide", motion.stdout, motion.stdout + motion.stderr)

    def test_missing_ready_selector_is_named(self):
        result = self.run_capture(CLEAN, ready="main .nope")
        self.assertIn('ready selector "main .nope" did not appear', result.stdout, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
