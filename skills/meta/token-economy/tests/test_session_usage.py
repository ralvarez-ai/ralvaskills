import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "session-usage.py"


def run_usage(*args: str, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        cwd=str(cwd) if cwd else None,
        env=env,
    )


def write_jsonl(path: Path, records: list[dict | str]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [r if isinstance(r, str) else json.dumps(r) for r in records]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def assistant_rec(
    msg_id: str | None,
    *,
    inp: int = 0,
    read: int = 0,
    cc_total: int = 0,
    e5: int = 0,
    e1: int = 0,
    out: int = 0,
    think: int = 0,
) -> dict:
    msg: dict = {
        "usage": {
            "input_tokens": inp,
            "cache_read_input_tokens": read,
            "cache_creation_input_tokens": cc_total,
            "cache_creation": {
                "ephemeral_5m_input_tokens": e5,
                "ephemeral_1h_input_tokens": e1,
            },
            "output_tokens": out,
            "output_tokens_details": {"thinking_tokens": think},
        }
    }
    if msg_id is not None:
        msg["id"] = msg_id
    return {"type": "assistant", "message": msg}


def hook_rec(*, content: str = "", stdout: str = "", name: str | None = None, event: str | None = None) -> dict:
    att: dict = {"type": "hook_success", "content": content, "stdout": stdout}
    if name is not None:
        att["hookName"] = name
    if event is not None:
        att["hookEvent"] = event
    return {"type": "attachment", "attachment": att}


def parse_row(output: str, label: str) -> list[str]:
    for line in output.splitlines():
        if line.startswith(label):
            return line.split()[1:]
    raise AssertionError(f"row {label!r} not found in:\n{output}")


class TestSessionUsage(unittest.TestCase):
    def test_single_transcript_dedup_unknown_ttl_and_malformed_lines(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write_jsonl(
                Path(tmp) / "sess-1.jsonl",
                [
                    "{not valid json",
                    assistant_rec("m1", inp=10, read=100, cc_total=50, e5=20, e1=10, out=5, think=2),
                    # Repeated id replaces previous usage for m1.
                    assistant_rec("m1", inp=20, read=200, cc_total=100, e5=40, e1=10, out=30, think=5),
                    # Missing id is still counted as its own request.
                    assistant_rec(None, inp=1000, read=1_500_000, cc_total=30, e5=20, e1=20, out=10, think=0),
                    {"type": "user", "message": {"role": "user", "content": "hi"}},
                ],
            )
            res = run_usage(str(path))

        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("session sess-1", res.stdout)
        # reqs=2, input=1020->1k, read=1500200->1.50M, w5m=60, w1h=30, w_unk=50, out=40, think=5, ctx_max=1501040->1.50M
        self.assertEqual(
            parse_row(res.stdout, "main"),
            ["2", "1k", "1.50M", "60", "30", "50", "40", "5", "1.50M"],
        )
        self.assertEqual(parse_row(res.stdout, "TOTAL"), parse_row(res.stdout, "main"))

    def test_subagents_and_total_aggregation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            main = write_jsonl(
                base / "parent.jsonl",
                [assistant_rec("p1", inp=100, read=500, out=50)],
            )
            write_jsonl(
                base / "parent" / "subagents" / "agent-a.jsonl",
                [assistant_rec("a1", inp=200, read=800, out=60)],
            )
            write_jsonl(
                base / "parent" / "nested" / "agent-b-long-name-123456789.jsonl",
                [assistant_rec("b1", inp=300, read=400, out=70)],
            )

            res = run_usage(str(main))

        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(parse_row(res.stdout, "main"), ["1", "100", "500", "0", "0", "0", "50", "0", "600"])
        self.assertEqual(parse_row(res.stdout, "agent-a"), ["1", "200", "800", "0", "0", "0", "60", "0", "1k"])
        # ctx_max is max(600, 1000, 700) == 1000, not sum.
        self.assertEqual(parse_row(res.stdout, "TOTAL"), ["3", "600", "2k", "0", "0", "0", "180", "0", "1k"])

    def test_hooks_top_8_and_fallback_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            records = [assistant_rec("m1", inp=10)]
            for i in range(9):
                records.append(hook_rec(content="x" * ((i + 1) * 10), name=f"hook-{i}"))
            records.append(hook_rec(stdout="y" * 200, event="PreToolUse"))
            records.append(hook_rec(content="z" * 150))
            path = write_jsonl(Path(tmp) / "hooks.jsonl", records)

            res = run_usage(str(path))

        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("hook output entering the context", res.stdout)
        hook_lines = res.stdout.split("hook output entering the context")[1].splitlines()[1:]
        self.assertEqual(len(hook_lines), 8)
        self.assertIn("200  PreToolUse", hook_lines[0])
        self.assertIn("150  ?", hook_lines[1])
        self.assertNotIn("hook-0", res.stdout)
        self.assertNotIn("hook-1", res.stdout)
        self.assertNotIn("hook-2", res.stdout)

    def test_missing_explicit_jsonl_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_usage(str(Path(tmp) / "missing.jsonl"))
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("transcript not found", res.stderr)

    def test_resolve_latest_and_prefix_via_claude_config_dir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            workdir = base / "my_proj"
            workdir.mkdir()
            config_dir = base / "claude-cfg"
            slug = re.sub(r"[^A-Za-z0-9-]", "-", str(workdir.resolve()))
            proj = config_dir / "projects" / slug

            older = write_jsonl(proj / "alpha-111.jsonl", [assistant_rec("a1", inp=10)])
            newer = write_jsonl(proj / "beta-222.jsonl", [assistant_rec("b1", inp=20)])
            os.utime(older, (1000, 1000))
            os.utime(newer, (2000, 2000))

            env = {**os.environ, "CLAUDE_CONFIG_DIR": str(config_dir)}
            latest = run_usage(cwd=workdir, env=env)
            by_prefix = run_usage("alpha", cwd=workdir, env=env)
            missing = run_usage("gamma", cwd=workdir, env=env)

        self.assertEqual(latest.returncode, 0, latest.stderr)
        self.assertIn("session beta-222", latest.stdout)
        self.assertEqual(by_prefix.returncode, 0, by_prefix.stderr)
        self.assertIn("session alpha-111", by_prefix.stdout)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("no transcript found", missing.stderr)


if __name__ == "__main__":
    unittest.main()
