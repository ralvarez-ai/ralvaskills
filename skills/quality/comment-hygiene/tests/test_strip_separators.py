#!/usr/bin/env python3
"""Tests for the separator stripper.

Run with: python3 -m unittest discover -s tests
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "strip_separators.py")


def load_module():
    spec = importlib.util.spec_from_file_location("strip_separators", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses resolve annotations via sys.modules
    spec.loader.exec_module(module)
    return module


class LineTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def rewrite(self, line, fam="hash"):
        return self.mod.rewrite_line(line + "\n", fam)

    def test_labeled_hash_keeps_label(self):
        self.assertEqual(self.rewrite("# -- recording " + "-" * 30), "# recording\n")

    def test_separator_only_hash_is_deleted(self):
        self.assertIsNone(self.rewrite("# " + "=" * 40))

    def test_labeled_slash_is_kept(self):
        self.assertEqual(self.rewrite("// --- Investments ---", "slash"), "// Investments\n")

    def test_box_drawing_label(self):
        self.assertEqual(self.rewrite("// \u2500\u2500\u2500 Section \u2500\u2500\u2500", "slash"), "// Section\n")

    def test_single_line_block(self):
        self.assertEqual(self.rewrite("/* ---------- states ---------- */", "slash"), "/* states */\n")

    def test_single_line_html(self):
        self.assertEqual(self.rewrite("<!-- ======== MOTOR ======== -->", "html"), "<!-- MOTOR -->\n")

    def test_css_comment_inside_html(self):
        self.assertEqual(self.rewrite("/* ---------- Fonts ---------- */", "html"), "/* Fonts */\n")

    def test_directive_untouched(self):
        for line in ("#!/bin/bash", "# noqa: E501", "# type: ignore", "//go:build linux",
                     "//nolint:errcheck", "// @ts-expect-error"):
            fam = "slash" if line.startswith("//") else "hash"
            self.assertEqual(self.rewrite(line, fam), line + "\n")

    def test_ascii_art_untouched(self):
        self.assertEqual(self.rewrite("# +----+----+"), "# +----+----+\n")

    def test_code_lines_untouched(self):
        self.assertEqual(self.rewrite('x = "// ----"'), 'x = "// ----"\n')
        self.assertEqual(self.rewrite("x := 1 /* ---- foo */", "slash"), "x := 1 /* ---- foo */\n")

    def test_plain_comment_untouched(self):
        self.assertEqual(self.rewrite("# just a comment"), "# just a comment\n")

    def test_prose_with_dashes_untouched(self):
        line = "// stripFrontmatter returns the content after the closing --- of the YAML"
        self.assertEqual(self.rewrite(line, "slash"), line + "\n")

    def test_coding_cookie_untouched(self):
        line = "# -*- coding: utf-8 -*-"
        self.assertEqual(self.rewrite(line), line + "\n")

    def test_trailing_run_after_short_label(self):
        self.assertEqual(self.rewrite("# tokens ----"), "# tokens\n")


class BlockTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_banner_opener_and_closer_merge(self):
        block = ["/* " + "=" * 20 + "\n", "   PlantTalk kit\n", "   " + "=" * 20 + " */\n"]
        self.assertEqual(self.mod.rewrite_block(block, "slash"), ["/* PlantTalk kit */\n"])

    def test_block_closer_only(self):
        block = ["/* header\n", "   more\n", "   " + "=" * 10 + " */\n"]
        self.assertEqual(self.mod.rewrite_block(block, "slash"),
                         ["/* header\n", "   more */\n"])

    def test_block_without_separators_is_untouched(self):
        block = ["/* header\n", "   text\n", " */\n"]
        self.assertIsNone(self.mod.rewrite_block(block, "slash"))

    def test_star_prefixed_block(self):
        block = ["/*\n", " * ---- section ----\n", " *\n", " * body\n", " */\n"]
        self.assertEqual(self.mod.rewrite_block(block, "slash"),
                         ["/*\n", " * section\n", " *\n", " * body\n", " */\n"])

    def test_html_block(self):
        block = ["<!-- " + "=" * 10 + "\n", "  MOTOR\n", "  " + "=" * 10 + " -->\n"]
        self.assertEqual(self.mod.rewrite_block(block, "html"), ["<!-- MOTOR -->\n"])


class ProcessTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_changes_carry_line_numbers(self):
        text = "x = 1\n# ---- a ----\n# --------\ny = 2\n"
        new, changes = self.mod.process(text, "hash")
        self.assertEqual(new, "x = 1\n# a\ny = 2\n")
        self.assertEqual([c[0] for c in changes], [2, 3])

    def test_clean_file_reports_nothing(self):
        new, changes = self.mod.process("# fine\ncode()\n", "hash")
        self.assertEqual(changes, [])
        self.assertEqual(new, "# fine\ncode()\n")


class CliTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()

    def test_check_then_fix(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# ===== section =====\nvalue = 1\n")
            with open(os.devnull, "w") as devnull:
                saved, sys.stdout = sys.stdout, devnull
                try:
                    code = self.mod.main(["--root", tmp])
                    fixed = self.mod.main(["--root", tmp, "--fix"])
                finally:
                    sys.stdout = saved
            self.assertEqual(code, 1)
            self.assertEqual(fixed, 0)
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "# section\nvalue = 1\n")


if __name__ == "__main__":
    unittest.main()
