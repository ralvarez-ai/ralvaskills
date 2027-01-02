#!/usr/bin/env python3
"""Unit tests for scripts/notify-on-finish (no real desktop notifications)."""

import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "notify-on-finish"


class NotifyOnFinishTests(unittest.TestCase):
    def _make_fake_notify(self, bin_dir: Path, capture: Path) -> None:
        bin_dir.mkdir(parents=True, exist_ok=True)
        ns = bin_dir / "notify-send"
        ns.write_text(
            f"#!/usr/bin/env bash\nprintf '%s\\n' \"$@\" > '{capture}'\n",
            encoding="utf-8",
        )
        ns.chmod(0o755)

    def _env(self, state_dir: Path, bin_dir: Path | None = None) -> dict[str, str]:
        env = os.environ.copy()
        env["NOTIFY_ON_FINISH_DIR"] = str(state_dir)
        env["NOTIFY_ON_FINISH_QUIET"] = "1"
        if bin_dir is not None:
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
        else:
            env["NOTIFY_ON_FINISH_NO_NOTIFY"] = "1"
        return env

    def test_wait_publishes_real_pid_and_hides_log_tail_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            state = root / "state"
            capture = root / "notify.txt"
            self._make_fake_notify(root / "bin", capture)
            res = subprocess.run(
                [
                    "bash",
                    str(SCRIPT),
                    "--wait",
                    "--label",
                    "job\nstate=done",
                    "--",
                    "bash",
                    "-c",
                    "echo SECRET_TOKEN_XYZ; exit 3",
                ],
                env=self._env(state, root / "bin"),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 3)
            body = capture.read_text(encoding="utf-8")
            self.assertIn("FAILED (exit 3)", body)
            self.assertNotIn("SECRET_TOKEN_XYZ", body)

            status = subprocess.run(
                ["bash", str(SCRIPT), "--status", "--json"],
                env=self._env(state),
                capture_output=True,
                text=True,
            )
            self.assertEqual(status.returncode, 0)
            rows = json.loads(status.stdout)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["state"], "failed")
            self.assertEqual(rows[0]["code"], 3)
            self.assertNotIn("\n", rows[0]["label"])

            # Verify --include-log-tail opts in to log tail.
            res2 = subprocess.run(
                [
                    "bash",
                    str(SCRIPT),
                    "--wait",
                    "--include-log-tail",
                    "--label",
                    "with-tail",
                    "--",
                    "bash",
                    "-c",
                    "echo TAIL_VISIBLE; exit 2",
                ],
                env=self._env(state, root / "bin"),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res2.returncode, 2)
            self.assertIn("TAIL_VISIBLE", capture.read_text(encoding="utf-8"))

    def test_detached_launch_records_pid_sidecar_before_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "state"
            res = subprocess.run(
                [
                    "bash",
                    str(SCRIPT),
                    "--silent",
                    "--label",
                    "sleeper",
                    "--",
                    "sleep",
                    "5",
                ],
                env=self._env(state),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            run_id = res.stdout.strip()
            pid_file = state / f"{run_id}.pid"
            self.assertTrue(pid_file.exists())
            pid = int(pid_file.read_text(encoding="utf-8").strip())
            self.assertGreater(pid, 0)
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
            time.sleep(0.1)

    def test_utf8_truncation_and_fmt_dur_edge_cases(self):
        out = subprocess.run(
            [
                "bash",
                "-c",
                f'source <(sed \'/^# main$/,$d\' "{SCRIPT}"); '
                'echo "$(trunc "αβγδεζηθ" 4)"; '
                'echo "$(fmt_dur -5)"; '
                'echo "$(fmt_dur abc)"; '
                'echo "$(fmt_dur 65)"',
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(out.returncode, 0, out.stderr)
        lines = out.stdout.splitlines()
        self.assertEqual(lines, ["αβγδ", "0s", "0s", "1m 05s"])

    def test_prune_skips_active_pid_and_unsafe_state_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            state = Path(tmp) / "notify-on-finish"
            state.mkdir()
            old_ts = time.time() - 40 * 86400

            # Active job older than 30 days (uses current python process PID, which is alive).
            active_meta = state / "active.meta"
            active_log = state / "active.log"
            active_meta.write_text(
                f"id=active\nlabel=keep\ncmd=x\nstate=running\ncode=-\nstart=100\nend=-\nduration=-\nlog={active_log}\npid={os.getpid()}\n",
                encoding="utf-8",
            )
            active_log.write_text("alive\n", encoding="utf-8")
            os.utime(active_meta, (old_ts, old_ts))
            os.utime(active_log, (old_ts, old_ts))

            # Finished job older than 30 days should be pruned.
            done_meta = state / "done.meta"
            done_log = state / "done.log"
            done_meta.write_text(
                f"id=done\nlabel=drop\ncmd=x\nstate=done\ncode=0\nstart=100\nend=101\nduration=1\nlog={done_log}\npid=999999\n",
                encoding="utf-8",
            )
            done_log.write_text("old\n", encoding="utf-8")
            os.utime(done_meta, (old_ts, old_ts))
            os.utime(done_log, (old_ts, old_ts))

            # Unrelated file older than 30 days should not be deleted.
            other = state / "keep.txt"
            other.write_text("user file\n", encoding="utf-8")
            os.utime(other, (old_ts, old_ts))

            res = subprocess.run(
                ["bash", str(SCRIPT), "--silent", "--wait", "--label", "new", "--", "true"],
                env=self._env(state),
                capture_output=True,
                text=True,
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue(active_meta.exists())
            self.assertTrue(active_log.exists())
            self.assertFalse(done_meta.exists())
            self.assertFalse(done_log.exists())
            self.assertTrue(other.exists())

            # safe_state_dir rejects /tmp directly.
            check = subprocess.run(
                [
                    "bash",
                    "-c",
                    f'STATE_DIR=/tmp; source <(sed \'/^# main$/,$d\' "{SCRIPT}"); safe_state_dir',
                ],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(check.returncode, 0)


if __name__ == "__main__":
    unittest.main()
