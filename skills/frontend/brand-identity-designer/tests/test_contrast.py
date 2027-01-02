#!/usr/bin/env python3
"""Tests for scripts/contrast.py WCAG contrast calculations and CLI."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "contrast.py"
sys.path.insert(0, str(HERE.parent / "scripts"))

import contrast  # noqa: E402


class ContrastMathTest(unittest.TestCase):
    def test_parse_color_valid_and_invalid(self) -> None:
        self.assertEqual(contrast.parse_color("#000"), (0, 0, 0))
        self.assertEqual(contrast.parse_color("#f8A"), (255, 136, 170))
        self.assertEqual(contrast.parse_color("  #112233 "), (17, 34, 51))
        self.assertEqual(contrast.parse_color("rgb(12, 34, 56)"), (12, 34, 56))
        for bad in ("#12", "#12345g", "rgb(256, 0, 0)", "rgb(-1, 0, 0)", "white"):
            with self.assertRaises(ValueError):
                contrast.parse_color(bad)

    def test_channel_luminance_and_ratio(self) -> None:
        self.assertAlmostEqual(contrast.channel(0), 0.0)
        self.assertAlmostEqual(contrast.channel(255), 1.0)
        self.assertLess(contrast.channel(10), 0.01)
        self.assertAlmostEqual(contrast.luminance((0, 0, 0)), 0.0)
        self.assertAlmostEqual(contrast.luminance((255, 255, 255)), 1.0)
        self.assertGreater(contrast.luminance((0, 255, 0)), contrast.luminance((255, 0, 0)))
        self.assertGreater(contrast.luminance((255, 0, 0)), contrast.luminance((0, 0, 255)))

        self.assertAlmostEqual(contrast.contrast_ratio((0, 0, 0), (255, 255, 255)), 21.0)
        self.assertAlmostEqual(contrast.contrast_ratio((255, 255, 255), (0, 0, 0)), 21.0)
        self.assertAlmostEqual(contrast.contrast_ratio((120, 120, 120), (120, 120, 120)), 1.0)

    def test_threshold_and_parse_pair(self) -> None:
        self.assertEqual(contrast.threshold_for("normal"), 4.5)
        self.assertEqual(contrast.threshold_for("large"), 3.0)
        self.assertEqual(contrast.threshold_for("ui"), 3.0)

        self.assertEqual(contrast.parse_pair("#000:#fff"), ("#000", "#fff", "normal"))
        self.assertEqual(contrast.parse_pair("#000:#fff:LARGE"), ("#000", "#fff", "large"))
        self.assertEqual(contrast.parse_pair("#000:#fff:ui"), ("#000", "#fff", "ui"))
        for bad in ("#000", "#000:#fff:ui:extra", "#000:#fff:aaa"):
            with self.assertRaises(argparse.ArgumentTypeError):
                contrast.parse_pair(bad)


class CLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_single_pair_pass_fail_and_large_flag(self) -> None:
        ok = self.run_cli("#000", "#fff")
        self.assertEqual(ok.returncode, 0, ok.stderr)
        self.assertIn("PASS #000 on #fff (normal): 21.00:1, needs 4.5:1", ok.stdout)

        # #808080 on #ffffff is 3.95:1: fails normal (4.5), passes large (3.0).
        fail_normal = self.run_cli("#808080", "#ffffff")
        self.assertEqual(fail_normal.returncode, 1)
        self.assertIn("FAIL #808080 on #ffffff (normal)", fail_normal.stdout)

        pass_large = self.run_cli("#808080", "#ffffff", "--large")
        self.assertEqual(pass_large.returncode, 0, pass_large.stderr)
        self.assertIn("PASS #808080 on #ffffff (large)", pass_large.stdout)

    def test_multiple_pairs_json_and_errors(self) -> None:
        proc = self.run_cli(
            "--pair", "#000000:#ffffff",
            "--pair", "#808080:#ffffff:ui",
            "--json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(len(data), 2)
        self.assertTrue(all(item["pass"] for item in data))
        self.assertEqual(data[1]["kind"], "ui")
        self.assertEqual(data[1]["threshold"], 3.0)

        mixed = self.run_cli(
            "--pair", "#000:#fff:normal",
            "--pair", "#ccc:#fff:ui",
            "--json",
        )
        self.assertEqual(mixed.returncode, 1)
        mixed_data = json.loads(mixed.stdout)
        self.assertTrue(mixed_data[0]["pass"])
        self.assertFalse(mixed_data[1]["pass"])

        self.assertEqual(self.run_cli().returncode, 2)
        self.assertEqual(self.run_cli("notacolor", "#fff").returncode, 2)


if __name__ == "__main__":
    unittest.main()
