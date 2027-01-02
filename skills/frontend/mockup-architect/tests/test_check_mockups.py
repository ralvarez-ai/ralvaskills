#!/usr/bin/env python3
"""Tests for scripts/check_mockups.py using temporary fixture trees."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "check_mockups.py"
sys.path.insert(0, str(HERE.parent / "scripts"))

import check_mockups  # noqa: E402


def write_file(path: Path, content: str | bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(content, bytes):
        path.write_bytes(content)
    else:
        path.write_text(content, encoding="utf-8")
    return path


def make_clean_tree(root: Path) -> Path:
    """Create a minimal valid mockups tree with one dated round."""
    write_file(root / "README.md", "# Mockups\n\n- [Round 1](2026-01-01/README.md)\n")
    rnd = root / "2026-01-01"
    write_file(rnd / "README.md", "# Round 1\n\nSee [gallery](index.html).\n")
    write_file(rnd / "styles.css", "body { background: url('bg.png'); }\n")
    write_file(rnd / "bg.png", b"\x89PNG\r\n\x1a\nbg-unique-bytes")
    write_file(
        rnd / "index.html",
        "<!doctype html><html><head><link rel=\"stylesheet\" href=\"styles.css\"></head>"
        "<body><a href=\"page.html\">Page</a></body></html>\n",
    )
    write_file(
        rnd / "page.html",
        "<!doctype html><html><head><link rel=\"stylesheet\" href=\"styles.css\"></head>"
        "<body><h1>Page</h1><img src=\"bg.png\" alt=\"bg\"></body></html>\n",
    )
    return rnd


class ParserAndHelpersTest(unittest.TestCase):
    def test_balanced_html_with_void_and_implicit_close(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "ok.html"
            write_file(
                html,
                "<html><body>"
                "<p>Intro<div>Block closes p</div>"
                "<ul><li>One<li>Two</li></ul>"
                "<table><tr><td>A<th>B</th><tr><td>C</td></tr></table>"
                "<br><img src=\"a.png\" srcset=\"b.png 1x, c.png 2x\">"
                "<div style=\"background-image:url('d.png')\"></div>"
                "<style>.x { background: url(\"e.png\"); }</style>"
                "</body></html>",
            )
            parser, _ = check_mockups.parse_html(html)
            self.assertEqual(parser.errors, [])
            self.assertEqual(parser.refs, ["a.png", "b.png", "c.png", "d.png", "e.png"])

    def test_srcset_with_data_uri_keeps_data_entry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "data.html"
            write_file(
                html,
                "<img srcset=\"data:image/png;base64,AAA 1x, real.png 2x\">",
            )
            parser, _ = check_mockups.parse_html(html)
            self.assertEqual(parser.errors, [])
            self.assertIn("real.png", parser.refs)

    def test_unbalanced_and_unclosed_tags_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            html = Path(tmp) / "bad.html"
            write_file(html, "<div><span>hi</div></p><section></b>")
            parser, _ = check_mockups.parse_html(html)
            joined = "\n".join(parser.errors)
            self.assertIn("closes past unclosed span", joined)
            self.assertIn("unexpected </p>", joined)
            self.assertIn("unmatched </b>", joined)
            self.assertIn("unclosed <section>", joined)

    def test_root_relative_and_local_target(self) -> None:
        base = Path("/tmp/mock/round")
        self.assertTrue(check_mockups.is_root_relative("/assets/app.css"))
        self.assertFalse(check_mockups.is_root_relative("assets/app.css"))
        self.assertFalse(check_mockups.is_root_relative("#top"))
        self.assertFalse(check_mockups.is_root_relative("//cdn.example/a.js"))
        self.assertFalse(check_mockups.is_root_relative("https://example.com/a.js"))
        self.assertIsNone(check_mockups.local_target(base, "mailto:a@b.c"))
        self.assertIsNone(check_mockups.local_target(base, "#anchor"))
        self.assertIsNone(check_mockups.local_target(base, "/abs.html"))
        self.assertEqual(
            check_mockups.local_target(base, "sub/my%20page.html?v=1#top"),
            (base / "sub" / "my page.html").resolve(),
        )

    def test_strip_md_code_and_md_refs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp) / "README.md"
            write_file(
                md,
                "Real [link](page.html) and `[ignored](nope.html)`.\n"
                "```md\n[fenced](nope2.html)\n```\n"
                "~~~\n[tilde](nope3.html)\n~~~\n"
                "Also [ok](sub/doc.md#h1).\n",
            )
            self.assertEqual(check_mockups.md_raw_refs(md), ["page.html", "sub/doc.md#h1"])

    def test_human_bytes_and_gitignore(self) -> None:
        self.assertEqual(check_mockups.human_bytes(512), "512.0 B")
        self.assertEqual(check_mockups.human_bytes(2048), "2.0 KB")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_file(root / ".gitignore", "# comment\n*.tmp\nbuild/\n/rootonly.html\n")
            patterns = check_mockups.load_gitignore_patterns(root)
            self.assertTrue(check_mockups.is_ignored(root / "a.tmp", root, patterns, False))
            self.assertTrue(check_mockups.is_ignored(root / "build", root, patterns, True))
            self.assertFalse(check_mockups.is_ignored(root / "build", root, patterns, False))
            self.assertTrue(check_mockups.is_ignored(root / "rootonly.html", root, patterns, False))
            self.assertFalse(check_mockups.is_ignored(root / "sub" / "rootonly.html", root, patterns, False))
            self.assertTrue(check_mockups.is_ignored(root / "shots", root, patterns, True))


class CheckTreeTest(unittest.TestCase):
    def test_clean_tree_and_round_have_no_errors_or_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rnd = make_clean_tree(root)
            report = check_mockups.check_tree(root, None, 50.0)
            self.assertEqual(report["errors"], [])
            self.assertEqual(report["warnings"], [])
            self.assertEqual(report["pages"], 2)

            round_report = check_mockups.check_tree(root, rnd, 50.0)
            self.assertEqual(round_report["errors"], [])
            self.assertEqual(round_report["warnings"], [])

    def test_broken_links_root_relative_and_baseline_exemption(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rnd = root / "2026-01-02"
            write_file(root / "README.md", "# Root\n")
            write_file(rnd / "README.md", "# R\n[bad](missing.md)\n[rr](/root.md)\n")
            write_file(rnd / "styles.css", "a{background:url('gone.png')} b{background:url('/abs.png')}")
            write_file(
                rnd / "index.html",
                "<html><body>"
                "<a href=\"missing.html\">M</a>"
                "<a href=\"/root.html\">R</a>"
                "<a href=\"baseline.html\">B</a>"
                "</body></html>",
            )
            write_file(
                rnd / "baseline.html",
                "<html><body><a href=\"/app/route\">Allowed</a><img src=\"/bad.png\"></body></html>",
            )
            report = check_mockups.check_tree(root, rnd, 50.0)
            joined = "\n".join(report["errors"])
            self.assertIn("broken link 'missing.html'", joined)
            self.assertIn("root-relative href '/root.html'", joined)
            self.assertIn("root-relative src '/bad.png'", joined)
            self.assertNotIn("'/app/route'", joined)
            self.assertIn("missing CSS url", joined)
            self.assertIn("root-relative CSS url '/abs.png'", joined)
            self.assertIn("broken markdown link", joined)
            self.assertIn("root-relative markdown link '/root.md'", joined)

    def test_gallery_coverage_and_missing_readmes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rnd = root / "2026-02-01"
            write_file(rnd / "a.html", "<html><body>A</body></html>")
            write_file(rnd / "b.html", "<html><body>B</body></html>")
            report = check_mockups.check_tree(root, None, 50.0)
            self.assertIn("missing root README.md", report["errors"])
            self.assertTrue(any("no index.html gallery" in e for e in report["errors"]))
            self.assertTrue(any("no README.md (legacy round)" in w for w in report["warnings"]))

            write_file(root / "README.md", "# Root\n")
            write_file(rnd / "index.html", "<html><body><a href=\"a.html\">A</a></body></html>")
            write_file(rnd / "baseline.html", "<html><body>Base</body></html>")
            round_report = check_mockups.check_tree(root, rnd, 50.0)
            self.assertTrue(any("does not link b.html" in e for e in round_report["errors"]))
            self.assertFalse(any("does not link baseline.html" in e for e in round_report["errors"]))
            self.assertTrue(any("missing round README.md" in e for e in round_report["errors"]))

    def test_unreferenced_duplicate_assets_and_budget(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rnd = make_clean_tree(root)
            same = b"\x89PNG\r\n\x1a\nsame-payload-bytes"
            write_file(rnd / "dup1.png", same)
            write_file(rnd / "dup2.png", same)
            write_file(rnd / "orphan.html", "<html><body>Orphan</body></html>")
            report = check_mockups.check_tree(root, rnd, 0.00001)
            self.assertEqual(len(report["duplicates"]), 1)
            self.assertEqual(len(report["duplicates"][0]["paths"]), 2)
            self.assertTrue(any("not referenced" in w and "dup1.png" in w for w in report["warnings"]))
            self.assertTrue(any("not referenced" in w and "orphan.html" in w for w in report["warnings"]))
            self.assertTrue(any("exceeds the" in w for w in report["warnings"]))
            self.assertTrue(any("duplicate asset group" in w for w in report["warnings"]))

    def test_non_directory_scope_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            file_path = write_file(root / "not_a_dir.txt", "x")
            report = check_mockups.check_tree(root, file_path, 50.0)
            self.assertTrue(any("scope is not a directory" in e for e in report["errors"]))

    def test_apply_baseline_filters_listed_rounds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline = write_file(root / ".check-baseline", "# ignore old\nmockups/2025-01-01/\n")
            report = {
                "errors": [
                    "2025-01-01/a.html: broken link",
                    "2026-01-01/b.html: broken link",
                ],
                "warnings": [
                    "2025-01-01: no README.md",
                    "2026-01-01: no README.md",
                ],
            }
            check_mockups.apply_baseline(report, baseline, root)
            self.assertEqual(report["errors"], ["2026-01-01/b.html: broken link"])
            self.assertEqual(report["warnings"], ["2026-01-01: no README.md"])
            self.assertEqual(report["baseline"], {"file": ".check-baseline", "ignored": 2})


class CLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_clean_tree_human_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rnd = make_clean_tree(root)
            proc = self.run_cli(str(root), "--round", str(rnd))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("OK - no static mockup issues found.", proc.stdout)

            jproc = self.run_cli(str(root), "--json")
            self.assertEqual(jproc.returncode, 0, jproc.stderr)
            data = json.loads(jproc.stdout)
            self.assertEqual(data["errors"], [])
            self.assertEqual(data["pages"], 2)

    def test_error_tree_exits_one_and_baseline_silences_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_file(root / "README.md", "# Root\n")
            rnd = root / "2025-05-05"
            write_file(rnd / "README.md", "# Old\n")
            write_file(rnd / "index.html", "<html><body><a href=\"gone.html\">x</a></body></html>")

            proc = self.run_cli(str(root))
            self.assertEqual(proc.returncode, 1)
            self.assertIn("ERROR 2025-05-05/index.html", proc.stdout)

            write_file(root / ".check-baseline", "2025-05-05\n")
            proc2 = self.run_cli(str(root), "--json")
            self.assertEqual(proc2.returncode, 0, proc2.stderr)
            data = json.loads(proc2.stdout)
            self.assertEqual(data["errors"], [])
            self.assertEqual(data["baseline"]["ignored"], 1)

    def test_invalid_cli_paths_exit_two(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = Path(tmp).parent
            self.assertEqual(self.run_cli(str(root / "missing")).returncode, 2)
            self.assertEqual(self.run_cli(str(root), "--round", str(root / "nope")).returncode, 2)
            self.assertEqual(self.run_cli(str(root), "--round", str(outside)).returncode, 2)
            self.assertEqual(self.run_cli(str(root), "--baseline", str(root / "no.base")).returncode, 2)


if __name__ == "__main__":
    unittest.main()
