#!/usr/bin/env python3
"""Unit tests for scripts/check-css.mjs (invokes node via subprocess)."""

import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check-css.mjs"
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "node not available")
class CheckCssTests(unittest.TestCase):
    def run_gate(self, config_path: Path, *roots: Path, cwd: Path | None = None) -> subprocess.CompletedProcess:
        cmd = [NODE, str(SCRIPT), "--config", str(config_path), *[str(r) for r in roots]]
        return subprocess.run(cmd, capture_output=True, text=True, cwd=str(cwd) if cwd else None)

    def test_missing_config_and_root_fail_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            missing_cfg = root / "nope.json"
            r1 = self.run_gate(missing_cfg, root)
            self.assertEqual(r1.returncode, 2)
            self.assertIn("failed to read config", r1.stderr)
            self.assertNotIn("node:fs", r1.stderr)

            cfg = root / "gate.json"
            cfg.write_text("{}", encoding="utf-8")
            r2 = self.run_gate(cfg, root / "missing-src")
            self.assertEqual(r2.returncode, 2)
            self.assertIn("source root not found", r2.stderr)
            self.assertNotIn("node:fs", r2.stderr)

    def test_custom_prop_not_matched_and_important_settled_value_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "app.css").write_text(
                ":root { --my-font-size: 0.75rem; }\n"
                ".ok { font-size: var(--my-font-size); }\n"
                ".bad { font-size: 0.75rem !important }\n",
                encoding="utf-8",
            )
            (src / "main.ts").write_text("import './app.css';\nexport const cls = 'ok bad';\n", encoding="utf-8")
            cfg = root / "gate.json"
            cfg.write_text(
                json.dumps({"settled": [{"prop": "^font-size$", "values": {"0.75rem": "--text-sm"}}]}),
                encoding="utf-8",
            )
            res = self.run_gate(cfg, src, cwd=root)
            self.assertEqual(res.returncode, 1)
            self.assertNotIn("--my-font-size: 0.75rem", res.stderr)
            self.assertIn("font-size: 0.75rem is the literal of --text-sm", res.stderr)
            self.assertIn("!important", res.stderr)

    def test_strips_comments_skips_build_dirs_and_checks_new_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "theme.css").write_text(".ghost { color: red; }\n.live { color: blue; }\n", encoding="utf-8")
            (src / "sub-theme.css").write_text(".sub { color: green; }\n", encoding="utf-8")
            (src / "page.astro").write_text(
                "---\nimport './sub-theme.css';\n// .ghost\n---\n"
                "<!-- theme.css -->\n"
                "<div class=\"live sub\"></div>\n",
                encoding="utf-8",
            )
            (src / "extra.mdx").write_text("import './unused.css';\n", encoding="utf-8")
            for skip in ("dist", "build", "coverage"):
                d = src / skip
                d.mkdir()
                (d / "bundle.css").write_text(".ignored-dead { color: black; }\n", encoding="utf-8")
                (d / "bundle.js").write_text("import './theme.css'; const x = 'ghost';\n", encoding="utf-8")
            cfg = root / "gate.json"
            cfg.write_text("{}", encoding="utf-8")
            res = self.run_gate(cfg, src, cwd=root)
            self.assertEqual(res.returncode, 1)
            self.assertIn(".ghost is named by no source", res.stderr)
            self.assertIn("theme.css: no stylesheet or source imports it", res.stderr)
            self.assertNotIn(".sub", res.stderr)
            self.assertNotIn(".live", res.stderr)
            self.assertNotIn(".ignored-dead", res.stderr)
            self.assertNotIn("sub-theme.css", res.stderr)

    def test_passes_with_cts_mts_cjs_imports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "src"
            src.mkdir()
            (src / "a.css").write_text(".a { color: red; }\n", encoding="utf-8")
            (src / "b.css").write_text(".b { color: blue; }\n", encoding="utf-8")
            (src / "c.css").write_text(".c { color: green; }\n", encoding="utf-8")
            (src / "one.cjs").write_text("require('./a.css'); module.exports = 'a';\n", encoding="utf-8")
            (src / "two.mts").write_text("import './b.css'; export const k = 'b';\n", encoding="utf-8")
            (src / "three.cts").write_text("import './c.css'; export const k = 'c';\n", encoding="utf-8")
            cfg = root / "gate.json"
            cfg.write_text("{}", encoding="utf-8")
            res = self.run_gate(cfg, src, cwd=root)
            self.assertEqual(res.returncode, 0, res.stderr)


if __name__ == "__main__":
    unittest.main()
