#!/usr/bin/env python3
"""Unit tests for scripts/audit.sh."""

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit.sh"


def make_env(home: Path, fake_bin: Path, *, include_opencode: bool = True) -> dict[str, str]:
    fake_bin.mkdir(parents=True, exist_ok=True)
    # Stub rtk, codegraph, and opencode so tool-dependent checks are deterministic.
    stubs = {
        "rtk": "#!/usr/bin/env bash\n[ \"$1\" = gain ] && exit 0\necho 'rtk 1.0'\n",
        "codegraph": "#!/usr/bin/env bash\necho 'codegraph 1.0'\n",
    }
    if include_opencode:
        stubs["opencode"] = "#!/usr/bin/env bash\necho 'opencode 1.0'\n"
    for name, content in stubs.items():
        p = fake_bin / name
        p.write_text(content, encoding="utf-8")
        p.chmod(0o755)
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["CLAUDE_CONFIG_DIR"] = str(home / ".claude")
    env["XDG_CONFIG_HOME"] = str(home / ".config")
    env["PATH"] = f"{fake_bin}:{env.get('PATH', '')}"
    return env


class AuditShTests(unittest.TestCase):
    def test_no_false_ok_from_comments_or_deny_lists(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            proj = root / "proj"
            (proj / ".claude").mkdir(parents=True)
            (home / ".claude").mkdir(parents=True)
            (home / ".config" / "opencode").mkdir(parents=True)
            (proj / ".claude" / "settings.json").write_text(
                json.dumps(
                    {
                        "permissions": {"deny": ["Bash(rtk *)", "Bash(context-mode *)", "Bash(codegraph prompt-hook)"]},
                        "hooks": {},
                    }
                ),
                encoding="utf-8",
            )
            (proj / "opencode.jsonc").write_text(
                '{\n  // context-mode rtk codegraph\n  "note": "a, ] b",\n  "mcp": {\n    "timeout": 5000,\n    "enabled": true,\n    "real": { "type": "local" },\n  },\n}\n',
                encoding="utf-8",
            )
            res = subprocess.run(
                ["bash", str(SCRIPT), str(proj)],
                env=make_env(home, root / "bin"),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertRegex(res.stdout, r"(?m)^GAP\s+context-mode/claude\b")
            self.assertRegex(res.stdout, r"(?m)^GAP\s+context-mode/opencode\b")
            self.assertRegex(res.stdout, r"(?m)^GAP\s+rtk/claude\b")
            self.assertRegex(res.stdout, r"(?m)^GAP\s+rtk/opencode\b")
            self.assertRegex(res.stdout, r"(?m)^GAP\s+codegraph/claude\b")
            self.assertRegex(res.stdout, r"(?m)^GAP\s+codegraph/opencode\b")
            self.assertNotIn("codegraph/prompt-hook", res.stdout)
            self.assertIn("opencode MCP servers         1: real", res.stdout)

    def test_fenced_code_blocks_glob_chars_and_hook_secret_redaction(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            proj = root / "proj[1]*?"
            (proj / ".claude").mkdir(parents=True)
            (home / ".claude").mkdir(parents=True)
            (proj / "fake.md").write_text("SHOULD NOT BE FOLLOWED\n", encoding="utf-8")
            (proj / "real.md").write_text("hello world\n", encoding="utf-8")
            (proj / "AGENTS.md").write_text(
                "```md\n@fake.md\n```\n@real.md\n",
                encoding="utf-8",
            )
            (proj / ".claude" / "settings.json").write_text(
                json.dumps(
                    {
                        "hooks": {
                            "PreToolUse": [
                                {
                                    "hooks": [
                                        {
                                            "type": "command",
                                            "command": "API_TOKEN=supersecret /usr/bin/myhook --bearer TOPSECRET123",
                                        }
                                    ]
                                }
                            ]
                        }
                    }
                ),
                encoding="utf-8",
            )
            res = subprocess.run(
                ["bash", str(SCRIPT), str(proj)],
                env=make_env(home, root / "bin", include_opencode=False),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("real.md", res.stdout)
            self.assertNotIn("fake.md", res.stdout)
            self.assertIn("myhook", res.stdout)
            self.assertNotIn("supersecret", res.stdout)
            self.assertNotIn("TOPSECRET123", res.stdout)

    def test_structured_ok_detection_and_jsonc_commas_in_strings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            proj = root / "proj"
            (proj / ".claude").mkdir(parents=True)
            (home / ".claude" / "plugins").mkdir(parents=True)
            (home / ".config" / "opencode").mkdir(parents=True)
            (proj / ".mcp.json").write_text(
                json.dumps({"mcpServers": {"codegraph": {"command": "codegraph", "alwaysLoad": True}}}),
                encoding="utf-8",
            )
            (home / ".claude" / "plugins" / "installed_plugins.json").write_text(
                json.dumps({"plugins": {"context-mode@local": []}}),
                encoding="utf-8",
            )
            (proj / ".claude" / "settings.json").write_text(
                json.dumps({"hooks": {"PreToolUse": [{"hooks": [{"type": "command", "command": "rtk hook"}]}]}}),
                encoding="utf-8",
            )
            (proj / "target.md").write_text("loaded\n", encoding="utf-8")
            (proj / "opencode.jsonc").write_text(
                '{\n  "instructions": ["target.md",],\n  "note": "x, } y",\n  "plugin": ["context-mode", "rtk"],\n  "mcp": { "servers": { "codegraph": { "type": "local" }, "bad": "str", }, },\n}\n',
                encoding="utf-8",
            )
            res = subprocess.run(
                ["bash", str(SCRIPT), str(proj)],
                env=make_env(home, root / "bin"),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertRegex(res.stdout, r"(?m)^OK\s+context-mode/claude\b")
            self.assertRegex(res.stdout, r"(?m)^OK\s+context-mode/opencode\b")
            self.assertRegex(res.stdout, r"(?m)^OK\s+rtk/claude\b")
            self.assertRegex(res.stdout, r"(?m)^OK\s+rtk/opencode\b")
            self.assertRegex(res.stdout, r"(?m)^OK\s+codegraph/claude\b")
            self.assertRegex(res.stdout, r"(?m)^OK\s+codegraph/opencode\b")
            self.assertIn("target.md", res.stdout)
            self.assertIn("opencode MCP servers         1: codegraph", res.stdout)


if __name__ == "__main__":
    unittest.main()
