#!/usr/bin/env python3
"""Unit tests for scripts/audit_web_source.py."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_web_source.py"
SPEC = importlib.util.spec_from_file_location("audit_web_source", SCRIPT)
audit = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(audit)


class ParseAndResolveTests(unittest.TestCase):
    def test_parse_block_ignores_comments_and_longer_selectors(self):
        css = """
        /* :root { --color-text: #ff0000; } */
        :root[data-theme="light"] {
          --color-text: #111111;
          --color-bg: #eeeeee;
        }
        :root-extra {
          --color-text: #00ff00;
        }
        :root {
          --color-text: #fafafa;
          --Color-Upper: #101010;
          --color-bg: #0f0f0f
        }
        """
        base = audit.parse_block(css, ":root")
        self.assertEqual(base["--color-text"], "#fafafa")
        self.assertEqual(base["--Color-Upper"], "#101010")
        self.assertEqual(base["--color-bg"], "#0f0f0f")

        light = audit.parse_block(css, ':root[data-theme="light"]')
        self.assertEqual(light["--color-text"], "#111111")

    def test_resolve_nested_var_fallback(self):
        tokens = {
            "--a": "var(--missing, var(--b))",
            "--b": "#123456",
            "--c": "var(--missing, #abcdef)",
            "--cycle1": "var(--cycle2)",
            "--cycle2": "var(--cycle1)",
        }
        self.assertEqual(audit.resolve_token(tokens, "--a"), "#123456")
        self.assertEqual(audit.resolve_token(tokens, "--c"), "#abcdef")
        self.assertIsNone(audit.resolve_token(tokens, "--cycle1"))

    def test_parse_colors_and_skip_translucent(self):
        self.assertEqual(audit.parse_color("#fff"), ((255, 255, 255), None))
        self.assertEqual(audit.parse_color("#ffff"), ((255, 255, 255), None))
        self.assertEqual(audit.parse_color("#112233ff"), ((17, 34, 51), None))
        self.assertEqual(audit.parse_color("rgb(10, 20, 30)"), ((10, 20, 30), None))
        self.assertEqual(audit.parse_color("rgb(100% 0% 50% / 1)"), ((255, 0, 128), None))
        self.assertEqual(audit.parse_color("hsl(0 100% 50%)"), ((255, 0, 0), None))

        oklch_white, err = audit.parse_color("oklch(1 0 0)")
        self.assertIsNone(err)
        self.assertEqual(oklch_white, (255, 255, 255))

        oklch_black, err = audit.parse_color("oklch(0% 0 120)")
        self.assertIsNone(err)
        self.assertEqual(oklch_black, (0, 0, 0))

        for bad in ("#fff8", "#11223380", "rgba(0, 0, 0, 0.5)", "oklch(0.6 0.2 150 / 0.5)", "color-mix(in srgb, red, blue)"):
            rgb, reason = audit.parse_color(bad)
            self.assertIsNone(rgb, bad)
            self.assertIsNotNone(reason, bad)

    def test_srgb_threshold_0_04045(self):
        # Channel 10 -> 10/255 = 0.039215... <= 0.04045; channel 11 -> 0.043137... > 0.04045
        low = audit.relative_luminance((10, 10, 10))
        expected_low = (10 / 255.0) / 12.92
        self.assertAlmostEqual(low, expected_low, places=10)

        high = audit.relative_luminance((11, 11, 11))
        srgb = 11 / 255.0
        expected_high = ((srgb + 0.055) / 1.055) ** 2.4
        self.assertAlmostEqual(high, expected_high, places=10)


class SweepAndCliTests(unittest.TestCase):
    def test_sweep_strips_comments_handles_jsx_gt_and_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "App.tsx").write_text(
                """
                // #ff0000
                /* bg-red-500 */
                export function App() {
                  return (
                    <>
                      {/* <div onClick={() => 1}>ignored</div> */}
                      <div data-gt={a > b} onClick={() => go()}>one</div>
                      <span onClick={pick}>two</span>
                      <li className="x" onClick={() => pick()}>three</li>
                      <div title="onClick">not clickable</div>
                    </>
                  );
                }
                """,
                encoding="utf-8",
            )
            (root / "Page.astro").write_text('<div class="bg-blue-500"></div>\n', encoding="utf-8")
            (root / "util.mjs").write_text("export const c = '#123456';\n", encoding="utf-8")
            for ignored in (".svelte-kit", "build", "coverage", "dist"):
                d = root / ignored
                d.mkdir()
                (d / "gen.js").write_text("export const bad = '#aaaaaa';\n", encoding="utf-8")

            res = audit.sweep_source(root, 300)
            self.assertEqual(res["production_files"], 3)
            counts = res["pattern_counts"]
            self.assertEqual(counts["div_onclick"], 1)
            self.assertEqual(counts["span_li_onclick"], 2)
            self.assertEqual(counts["hex_literal"], 1)
            self.assertEqual(counts["tailwind_palette"], 1)

    def test_strict_flag_and_skip_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "a.ts").write_text("export const x = 1;\n", encoding="utf-8")
            tokens = root / "tokens.css"
            tokens.write_text(
                """
                :root {
                  --color-text: #777777;
                  --color-bg: #888888;
                  --color-muted: rgba(0, 0, 0, 0.5);
                }
                """,
                encoding="utf-8",
            )
            r_default = subprocess.run(
                [sys.executable, str(SCRIPT), str(src), "--tokens", str(tokens), "--json"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_default.returncode, 0)
            data = json.loads(r_default.stdout)
            self.assertEqual(len(data["contrast"]["failures"]), 1)
            self.assertEqual(len(data["contrast"]["skipped"]), 1)

            r_strict = subprocess.run(
                [sys.executable, str(SCRIPT), str(src), "--tokens", str(tokens), "--strict"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r_strict.returncode, 1)
            self.assertIn("FAIL [base] text/bg", r_strict.stdout)
            self.assertIn("WARN SKIP [base] muted/bg", r_strict.stdout)


if __name__ == "__main__":
    unittest.main()
