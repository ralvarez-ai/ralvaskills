#!/usr/bin/env python3
"""Tests for scripts/narration_lint.py using temporary JSON scripts."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "narration_lint.py"
sys.path.insert(0, str(HERE.parent / "scripts"))

import narration_lint  # noqa: E402


def base_cfg(**overrides: object) -> dict:
    cfg: dict = {
        **narration_lint.DEFAULTS,
        "limits": dict(narration_lint.DEFAULT_LIMITS),
    }
    cfg.update(overrides)
    return cfg


class HelperTest(unittest.TestCase):
    def test_words_sentences_budget_and_clip(self) -> None:
        self.assertEqual(narration_lint.words("One, two -- three 4!"), ["One,", "two", "three", "4!"])
        self.assertEqual(narration_lint.sentences("First. Second! Third?"), ["First.", "Second!", "Third?"])
        self.assertEqual(narration_lint.budget_words(10, 0.5, 0.5, 2.5), 22)
        self.assertEqual(narration_lint.budget_words(0.5, 0.5, 0.5, 2.5), 0)
        self.assertEqual(narration_lint.clip("short", 10), "short")
        self.assertEqual(narration_lint.clip("a" * 20, 10), "aaaaaaa...")

    def test_say_map_and_longest_first_spoken_expansion(self) -> None:
        glossary = [
            {"term": "API", "say": "A P I"},
            {"term": "API key", "say": "A P I key token"},
            {"term": "EMPTY", "say": "   "},
            {"term": 123, "say": "ignored"},
        ]
        say_map = narration_lint.build_say_map(glossary)
        self.assertEqual(say_map, {"API": "A P I", "API key": "A P I key token"})
        expanded = narration_lint.spoken_words("Use API and API key with APIS.", say_map)
        self.assertEqual(expanded, ["Use", "A", "P", "I", "and", "A", "P", "I", "key", "token", "with", "APIS."])


class CheckSceneTest(unittest.TestCase):
    def test_clean_scene_has_no_findings(self) -> None:
        scene = {"id": "intro", "seconds": 10, "narration": "Check the input. Start the motor."}
        findings, used, allowed = narration_lint.check_scene(scene, base_cfg(), [])
        self.assertEqual(findings, [])
        self.assertEqual(used, 6)
        self.assertEqual(allowed, 22)

    def test_sentence_limit_contraction_symbol_and_passive(self) -> None:
        long_sentence = " ".join(["word"] * 21) + "."
        scene = {
            "id": "rules",
            "narration": f"{long_sentence} Don't rush. Use a→b. The valve is closed.",
        }
        findings, _, _ = narration_lint.check_scene(scene, base_cfg(), [])
        messages = [(f.level, f.message) for f in findings]
        self.assertTrue(any(lvl == "error" and "21 words (limit 20)" in m for lvl, m in messages))
        self.assertTrue(any(lvl == "error" and "contraction" in m for lvl, m in messages))
        self.assertTrue(any(lvl == "error" and "symbol that cannot be spoken" in m for lvl, m in messages))
        self.assertTrue(any(lvl == "warning" and "passive voice" in m for lvl, m in messages))

    def test_paragraph_sentence_limit_warns(self) -> None:
        text = " ".join(f"Step {i}." for i in range(1, 8))
        findings, _, _ = narration_lint.check_scene({"id": "p", "narration": text}, base_cfg(), [])
        self.assertTrue(any(f.level == "warning" and "7 sentences (limit 6)" in f.message for f in findings))

    def test_glossary_avoid_and_spoken_budget_overrun(self) -> None:
        glossary = [
            {"term": "scan cycle", "avoid": ["scan loop"], "say": "scan cycle"},
            {"term": "PLC", "say": "programmable logic controller"},
        ]
        scene = {
            "id": "g",
            "seconds": 3,
            "narration": "Read the PLC scan loop now.",
        }
        # available seconds = 3 - 0.5 - 0.5 = 2.0 => budget 5 words; spoken = 8 words
        findings, used, allowed = narration_lint.check_scene(scene, base_cfg(), glossary)
        self.assertEqual(used, 8)
        self.assertEqual(allowed, 5)
        msgs = [f.message for f in findings]
        self.assertTrue(any("uses 'scan loop'" in m for m in msgs))
        self.assertTrue(any("8 spoken words, budget 5" in m for m in msgs))

    def test_scene_without_seconds_skips_budget(self) -> None:
        scene = {"id": "nobudget", "narration": "Short line."}
        findings, used, allowed = narration_lint.check_scene(scene, base_cfg(), [])
        self.assertEqual(findings, [])
        self.assertEqual(used, 2)
        self.assertEqual(allowed, 0)


class CheckAudioTest(unittest.TestCase):
    def test_missing_audio_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            findings, length = narration_lint.check_audio({"id": "s1", "seconds": 10}, base_cfg(), Path(tmp))
            self.assertIsNone(length)
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0].level, "warning")
            self.assertIn("no audio file", findings[0].message)

    def test_audio_unmeasurable_fits_and_overruns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            audio_dir = Path(tmp)
            (audio_dir / "s1.wav").write_bytes(b"fake")
            scene = {"id": "s1", "seconds": 5}

            with mock.patch.object(narration_lint, "audio_seconds", return_value=None):
                findings, length = narration_lint.check_audio(scene, base_cfg(), audio_dir)
                self.assertIsNone(length)
                self.assertEqual(findings[0].level, "warning")
                self.assertIn("could not measure", findings[0].message)

            with mock.patch.object(narration_lint, "audio_seconds", return_value=3.5):
                findings, length = narration_lint.check_audio(scene, base_cfg(), audio_dir)
                self.assertEqual(findings, [])
                self.assertEqual(length, 3.5)

            with mock.patch.object(narration_lint, "audio_seconds", return_value=4.5):
                findings, length = narration_lint.check_audio(scene, base_cfg(), audio_dir)
                self.assertEqual(length, 4.5)
                self.assertEqual(findings[0].level, "error")
                self.assertIn("audio is 4.50 s", findings[0].message)


class CLITest(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=30,
        )

    def write_script(self, directory: Path, payload: dict) -> Path:
        path = directory / "script.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        return path

    def test_clean_exit_zero_and_strict_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clean = self.write_script(
                root,
                {"scenes": [{"id": "a", "seconds": 10, "narration": "Open the lid. Check the seal."}]},
            )
            proc = self.run_cli(str(clean))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("0 error(s), 0 warning(s)", proc.stdout)

            warn = self.write_script(
                root,
                {"scenes": [{"id": "a", "seconds": 10, "narration": "The seal is checked."}]},
            )
            self.assertEqual(self.run_cli(str(warn)).returncode, 0)
            proc_strict = self.run_cli(str(warn), "--strict")
            self.assertEqual(proc_strict.returncode, 1)
            self.assertIn("0 error(s), 1 warning(s)", proc_strict.stdout)

    def test_error_exit_one_and_missing_audio_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bad = self.write_script(
                root,
                {"scenes": [{"id": "a", "seconds": 10, "narration": "Don't stop."}]},
            )
            proc = self.run_cli(str(bad))
            self.assertEqual(proc.returncode, 1)
            self.assertIn("1 error(s)", proc.stdout)

            good = self.write_script(
                root,
                {"scenes": [{"id": "a", "seconds": 10, "narration": "Stop the pump."}]},
            )
            audio = root / "audio"
            audio.mkdir()
            proc_audio = self.run_cli(str(good), "--audio-dir", str(audio))
            self.assertEqual(proc_audio.returncode, 0)
            self.assertIn("no audio file", proc_audio.stdout)
            self.assertEqual(self.run_cli(str(good), "--audio-dir", str(audio), "--strict").returncode, 1)


if __name__ == "__main__":
    unittest.main()
