#!/usr/bin/env python3
"""Tests for scripts/check_images.py using synthetic PNG and JPEG headers."""

from __future__ import annotations

import argparse
import json
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "check_images.py"
sys.path.insert(0, str(HERE.parent / "scripts"))

import check_images  # noqa: E402


def make_png(width: int, height: int) -> bytes:
    ihdr_data = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr_data)) + b"IHDR" + ihdr_data + b"\x00\x00\x00\x00"


def make_jpeg(width: int, height: int, components: int = 3, marker: int = 0xC0) -> bytes:
    app0 = b"\xff\xe0" + struct.pack(">H", 16) + b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof_body = struct.pack(">BHHB", 8, height, width, components) + (b"\x01\x11\x00" * components)
    sof = bytes((0xFF, marker)) + struct.pack(">H", len(sof_body) + 2) + sof_body
    return b"\xff\xd8" + app0 + sof + b"\xff\xd9"


class ParserAndReaderTest(unittest.TestCase):
    def test_read_png_valid_and_invalid(self) -> None:
        self.assertEqual(check_images.read_png(make_png(1080, 1350)), (1080, 1350))
        with self.assertRaises(ValueError):
            check_images.read_png(b"not a png")
        with self.assertRaises(ValueError):
            check_images.read_png(b"\x89PNG\r\n\x1a\nshort")

    def test_read_jpeg_variants_and_errors(self) -> None:
        self.assertEqual(check_images.read_jpeg(make_jpeg(800, 600, 3, 0xC0)), (800, 600, 3))
        self.assertEqual(check_images.read_jpeg(make_jpeg(640, 480, 3, 0xC2)), (640, 480, 3))
        self.assertEqual(check_images.read_jpeg(make_jpeg(100, 100, 4)), (100, 100, 4))
        self.assertEqual(check_images.read_jpeg(make_jpeg(100, 100, 1)), (100, 100, 1))

        # Extra 0xFF padding before SOF marker is skipped cleanly.
        padded = b"\xff\xd8\xff\xff" + make_jpeg(320, 240, 3)[2:]
        self.assertEqual(check_images.read_jpeg(padded), (320, 240, 3))

        with self.assertRaises(ValueError):
            check_images.read_jpeg(b"not jpeg")
        with self.assertRaises(ValueError):
            check_images.read_jpeg(b"\xff\xd8\xff\xd9")
        with self.assertRaises(ValueError):
            check_images.read_jpeg(make_jpeg(0, 100, 3))

    def test_inspect_and_arg_parsers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            png = root / "a.png"
            png.write_bytes(make_png(100, 200))
            self.assertEqual(
                check_images.inspect(png),
                {"path": str(png), "format": "png", "width": 100, "height": 200},
            )
            bad = root / "a.gif"
            bad.write_bytes(b"GIF89a")
            with self.assertRaises(ValueError):
                check_images.inspect(bad)

        self.assertEqual(check_images.parse_size("1080x1350"), (1080, 1350))
        self.assertEqual(check_images.parse_ratio("4:5"), (4, 5))
        for raw in ("0x100", "100", "axb"):
            with self.assertRaises(argparse.ArgumentTypeError):
                check_images.parse_size(raw)
        for raw in ("4:0", "4x5", "a:b"):
            with self.assertRaises(argparse.ArgumentTypeError):
                check_images.parse_ratio(raw)


class CLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_pass_with_format_expect_and_ratio(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            jpg = root / "post.jpg"
            jpg.write_bytes(make_jpeg(1080, 1350, 3))
            proc = self.run_cli("--format", "jpeg", "--expect", "1080x1350", "--ratio", "4:5", str(jpg))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("PASS", proc.stdout)

            # Within 1% ratio tolerance passes.
            near = root / "near.png"
            near.write_bytes(make_png(1008, 1250))
            self.assertEqual(self.run_cli("--ratio", "4:5", str(near)).returncode, 0)

    def test_jpeg_component_rejections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmyk = root / "cmyk.jpg"
            gray = root / "gray.jpg"
            two = root / "two.jpg"
            cmyk.write_bytes(make_jpeg(100, 100, 4))
            gray.write_bytes(make_jpeg(100, 100, 1))
            two.write_bytes(make_jpeg(100, 100, 2))

            p4 = self.run_cli(str(cmyk))
            self.assertEqual(p4.returncode, 1)
            self.assertIn("CMYK/YCCK", p4.stdout)

            p1 = self.run_cli(str(gray))
            self.assertEqual(p1.returncode, 1)
            self.assertIn("grayscale", p1.stdout)

            p2 = self.run_cli(str(two))
            self.assertEqual(p2.returncode, 1)
            self.assertIn("2 components", p2.stdout)

    def test_mismatches_missing_file_and_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            png = root / "wide.png"
            png.write_bytes(make_png(1200, 600))
            proc = self.run_cli(
                "--format", "jpeg", "--expect", "1080x1080", "--ratio", "4:5", "--json", str(png), str(root / "missing.png")
            )
            self.assertEqual(proc.returncode, 1)
            data = json.loads(proc.stdout)
            self.assertFalse(data[0]["pass"])
            self.assertEqual(len(data[0]["problems"]), 3)
            self.assertIn("error", data[1])


if __name__ == "__main__":
    unittest.main()
