#!/usr/bin/env python3
"""Tests for scripts/check_svg.py using temporary SVG fixtures."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "check_svg.py"
sys.path.insert(0, str(HERE.parent / "scripts"))

import check_svg  # noqa: E402

VALID_SVG = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<defs><linearGradient id="g"><stop offset="0%" stop-color="#000"/></linearGradient></defs>'
    '<rect width="100" height="100" fill="url(#g)"/>'
    '<path d="M0 0 L50 50 Z"/>'
    '</svg>\n'
)


def write_svg(directory: Path, name: str, content: str) -> Path:
    path = directory / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


class HelperTest(unittest.TestCase):
    def test_local_name_and_decode_css(self) -> None:
        self.assertEqual(check_svg.local_name("{http://www.w3.org/2000/svg}path"), "path")
        self.assertEqual(check_svg.local_name("rect"), "rect")
        decoded = check_svg.decode_css("/* note */\\6a avascript:alert(1)")
        self.assertEqual(decoded, "javascript:alert(1)")
        self.assertEqual(check_svg.normalize_for_scheme(" java\n\tscript:1"), "javascript:1")

    def test_collect_svgs_recurses_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = write_svg(root, "a.svg", VALID_SVG)
            b = write_svg(root, "sub/b.svg", VALID_SVG)
            (root / "ignore.txt").write_text("hi", encoding="utf-8")
            self.assertEqual(check_svg.collect_svgs([str(root)]), [a, b])
            self.assertEqual(check_svg.collect_svgs([str(a)]), [a])


class CheckSvgTest(unittest.TestCase):
    def test_valid_svg_passes_and_counts_shapes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_svg(Path(tmp), "ok.svg", VALID_SVG)
            ok, msg = check_svg.check_svg(path, False, False, None)
            self.assertTrue(ok, msg)
            self.assertIn("PASS", msg)
            self.assertIn("viewBox=0 0 100 100", msg)
            self.assertIn("shapes=2", msg)

    def test_missing_file_and_bad_xml_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ok, msg = check_svg.check_svg(root / "nope.svg", False, False, None)
            self.assertFalse(ok)
            self.assertIn("file not found", msg)

            broken = write_svg(root, "bad.svg", "<svg viewBox='0 0 10 10'><g></svg>")
            ok, msg = check_svg.check_svg(broken, False, False, None)
            self.assertFalse(ok)
            self.assertIn("invalid XML", msg)

            wrong_root = write_svg(root, "root.svg", "<html viewBox='0 0 10 10'/>")
            ok, msg = check_svg.check_svg(wrong_root, False, False, None)
            self.assertFalse(ok)
            self.assertIn("expected <svg>", msg)

    def test_viewbox_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, svg, expected in (
                ("missing.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>', "missing viewBox"),
                ("bad.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10"/>', "invalid viewBox"),
                ("zero.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 0 10"/>', "positive"),
            ):
                ok, msg = check_svg.check_svg(write_svg(root, name, svg), False, False, None)
                self.assertFalse(ok)
                self.assertIn(expected, msg)

            sci = write_svg(root, "sci.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0,0,1e2,5.5"/>')
            ok, msg = check_svg.check_svg(sci, False, False, None)
            self.assertTrue(ok, msg)

    def test_max_kb_limit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_svg(Path(tmp), "big.svg", VALID_SVG)
            ok, msg = check_svg.check_svg(path, False, False, 0.05)
            self.assertFalse(ok)
            self.assertIn("exceeds --max-kb", msg)
            ok2, _ = check_svg.check_svg(path, False, False, 10.0)
            self.assertTrue(ok2)

    def test_dtd_pi_and_comment_handling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            commented = write_svg(
                root,
                "c.svg",
                VALID_SVG.replace('<?xml version="1.0" encoding="UTF-8"?>\n', '<?xml version="1.0" encoding="UTF-8"?>\n<!-- <!DOCTYPE svg> -->\n'),
            )
            self.assertTrue(check_svg.check_svg(commented, False, False, None)[0])

            dtd = write_svg(
                root,
                "d.svg",
                '<!DOCTYPE svg [<!ENTITY x "1">]>' + VALID_SVG.replace('<?xml version="1.0" encoding="UTF-8"?>\n', ""),
            )
            ok, msg = check_svg.check_svg(dtd, False, False, None)
            self.assertFalse(ok)
            self.assertIn("<!DOCTYPE>", msg)

            pi = write_svg(root, "p.svg", '<?xml-stylesheet href="a.css"?>' + VALID_SVG.replace('<?xml version="1.0" encoding="UTF-8"?>\n', ""))
            ok, msg = check_svg.check_svg(pi, False, False, None)
            self.assertFalse(ok)
            self.assertIn("<?xml-stylesheet?>", msg)

    def test_forbidden_elements_and_text_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for tag in ("script", "foreignObject", "image", "animate"):
                svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><{tag}/></svg>'
                ok, msg = check_svg.check_svg(write_svg(root, f"{tag}.svg", svg), False, False, None)
                self.assertFalse(ok)
                self.assertIn(f"<{tag.lower()}>", msg)

            text_svg = write_svg(
                root,
                "t.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><text><tspan>Hi</tspan></text></svg>',
            )
            self.assertFalse(check_svg.check_svg(text_svg, False, False, None)[0])
            self.assertTrue(check_svg.check_svg(text_svg, True, False, None)[0])

    def test_event_handlers_schemes_and_css_obfuscation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ev = write_svg(
                root,
                "ev.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><rect onclick="x()"/></svg>',
            )
            ok, msg = check_svg.check_svg(ev, False, False, None)
            self.assertFalse(ok)
            self.assertIn("event handler", msg)

            js_css = write_svg(
                root,
                "css.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
                '<style>.a{fill:url(\\6a avascript:alert(1))}</style></svg>',
            )
            ok, msg = check_svg.check_svg(js_css, False, False, None)
            self.assertFalse(ok)
            self.assertIn("forbidden URI scheme", msg)

            at_import = write_svg(
                root,
                "imp.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
                '<style>@import url("https://example.com/a.css");</style></svg>',
            )
            ok, msg = check_svg.check_svg(at_import, False, False, None)
            self.assertFalse(ok)
            self.assertIn("@import", msg)
            self.assertTrue(check_svg.check_svg(at_import, False, True, None)[0])

    def test_external_refs_and_namespaces(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ext = write_svg(
                root,
                "ext.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" xmlns:custom="http://evil.example/ns" '
                'xml:base="https://evil.example/" viewBox="0 0 10 10">'
                '<use href="other.svg#s" fill="url(other.svg#g)"/>'
                '<desc>See https://example.com</desc></svg>',
            )
            ok, msg = check_svg.check_svg(ext, False, False, None)
            self.assertFalse(ok)
            self.assertIn("external namespace URI", msg)
            self.assertIn("xml:base", msg)
            self.assertIn("non-fragment reference", msg)
            self.assertIn("non-fragment url()", msg)
            self.assertIn("external HTTP(S) URL", msg)
            self.assertTrue(check_svg.check_svg(ext, False, True, None)[0])

            frag = write_svg(
                root,
                "frag.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10">'
                '<rect id="r" width="5" height="5"/><use href="#r"/></svg>',
            )
            self.assertTrue(check_svg.check_svg(frag, False, False, None)[0])


class CLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_cli_pass_fail_flags_and_empty_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            empty = root / "empty"
            empty.mkdir()
            proc_empty = self.run_cli(str(empty))
            self.assertEqual(proc_empty.returncode, 1)
            self.assertIn("No SVG files found.", proc_empty.stderr)

            good = write_svg(root, "good.svg", VALID_SVG)
            self.assertEqual(self.run_cli(str(good)).returncode, 0)

            txt = write_svg(
                root,
                "txt.svg",
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><text>Hi</text></svg>',
            )
            self.assertEqual(self.run_cli(str(txt)).returncode, 1)
            self.assertEqual(self.run_cli("--allow-text", str(txt)).returncode, 0)


if __name__ == "__main__":
    unittest.main()
