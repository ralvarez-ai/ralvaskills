#!/usr/bin/env python3
"""Unit tests for scripts/contact_sheet.py."""

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "contact_sheet.py"
SPEC = importlib.util.spec_from_file_location("contact_sheet", SCRIPT)
cs = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(cs)


class ContactSheetTests(unittest.TestCase):
    def test_duration_checks_returncode_and_empty_stdout(self):
        fail = subprocess.CompletedProcess([], 1, "", "boom")
        with patch.object(cs, "run", return_value=fail):
            with self.assertRaisesRegex(RuntimeError, "ffprobe failed"):
                cs.duration(Path("x.mp4"))

        empty = subprocess.CompletedProcess([], 0, "\n", "")
        with patch.object(cs, "run", return_value=empty):
            with self.assertRaisesRegex(RuntimeError, "empty duration"):
                cs.duration(Path("x.mp4"))

        bad = subprocess.CompletedProcess([], 0, "N/A\n", "")
        with patch.object(cs, "run", return_value=bad):
            with self.assertRaisesRegex(RuntimeError, "empty duration"):
                cs.duration(Path("x.mp4"))

        ok = subprocess.CompletedProcess([], 0, "12.5\n", "")
        with patch.object(cs, "run", return_value=ok):
            self.assertEqual(cs.duration(Path("x.mp4")), 12.5)

    def test_escape_drawtext_escapes_special_chars(self):
        escaped = cs.escape_drawtext("a,b;c[d]e\"f:g\\h'i")
        for needle in (r"\,", r"\;", r"\[", r"\]", r"\"", r"\:"):
            self.assertIn(needle, escaped)
        self.assertNotIn("'", escaped)

    def test_moments_validates_at_every_and_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaisesRegex(ValueError, "--at"):
                cs.moments(root / "v.mp4", None, 1.5, 5.0)
            with self.assertRaisesRegex(ValueError, "--every"):
                cs.moments(root / "v.mp4", None, 0.5, 0.0)

            bad_sec = root / "bad.JSON"
            bad_sec.write_text(json.dumps([{"id": "s1", "start": 5, "end": 2}]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "end .* < start"):
                cs.moments(root / "v.mp4", bad_sec, 0.5, 5.0)

            good_sec = root / "good.JSON"
            good_sec.write_text(json.dumps([{"id": "s1", "start": 2, "end": 6}]), encoding="utf-8")
            self.assertEqual(cs.moments(root / "v.mp4", good_sec, 0.5, 5.0), [("s1", 4.0)])

    def test_main_validates_cli_flags_and_uppercase_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "v.mp4"
            video.write_bytes(b"")
            with self.assertRaises(SystemExit) as cm:
                cs.main([str(video), "--cols", "0"])
            self.assertIn("--cols", str(cm.exception))

            with self.assertRaises(SystemExit) as cm:
                cs.main([str(video), "--every", "-1"])
            self.assertIn("--every", str(cm.exception))

            with self.assertRaises(SystemExit) as cm:
                cs.main([str(video), "--at", "1.2"])
            self.assertIn("--at", str(cm.exception))

            sec = root / "S.JSON"
            sec.write_text(json.dumps([{"id": "one", "start": 0, "end": 2}]), encoding="utf-8")

            def fake_run(cmd: list[str]) -> subprocess.CompletedProcess:
                if cmd[0] == "ffprobe":
                    return subprocess.CompletedProcess(cmd, 0, "2.0\n", "")
                Path(cmd[-1]).write_bytes(b"PNG")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with patch.object(cs, "run", side_effect=fake_run):
                rc = cs.main([str(video), str(sec)])
            self.assertEqual(rc, 0)
            self.assertTrue(video.with_suffix(".sheet.png").exists())


if __name__ == "__main__":
    unittest.main()
