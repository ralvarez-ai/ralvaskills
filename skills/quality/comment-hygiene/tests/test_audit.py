#!/usr/bin/env python3
"""Tests for the comment-hygiene scanners.

Run with: python3 -m unittest discover -s tests
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "scripts", "audit_comments.py")
FIXTURES = os.path.join(HERE, "testdata")


def load_module():
    spec = importlib.util.spec_from_file_location("audit_comments", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses resolve annotations via sys.modules
    spec.loader.exec_module(module)
    return module


class ScanTest(unittest.TestCase):
    def setUp(self):
        self.mod = load_module()
        self.cfg = self.mod.Cfg.from_args(self.mod.argparse.Namespace(
            line=100, run=4, block_lines=4, block_chars=240,
            doc_lines=4, doc_chars=240, severe_line=160, severe_run=8,
            severe_block_lines=10, severe_block_chars=800,
            move_chars=2000, move_lines=30,
        ))

    def findings(self, path):
        return self.mod.scan_file(path, self.cfg)

    def test_go_ignores_directives_and_raw_strings(self):
        rows = self.findings(os.path.join(FIXTURES, "go", "directives.go"))
        kinds = sorted(r[2] for r in rows)
        self.assertEqual(kinds, ["block", "line", "run"])
        for row in rows:
            self.assertNotIn("go:build", row[7])
            self.assertNotIn("raw string", row[7])

    def test_python_reports_docstring_run_and_long_line(self):
        rows = self.findings(os.path.join(FIXTURES, "py", "directives.py"))
        kinds = sorted(r[2] for r in rows)
        self.assertEqual(kinds, ["docstring", "line", "run"])
        for row in rows:
            self.assertNotIn("noqa", row[7])

    def test_really_long_block_is_a_docs_move(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "long.go")
            body = " ".join(["word"] * 450)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("package x\n\n/*\n" + body + "\n*/\nvar X = 1\n")
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["move"])

    def test_long_block_stays_severe(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "long.go")
            body = " ".join(["word"] * 300)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("package x\n\n/*\n" + body + "\n*/\nvar X = 1\n")
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_contract_docstring_is_not_moved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "contract.py")
            body = " ".join(["word"] * 450)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('"""Summary\n\nArgs:\n    x: ' + body + '\n"""\n')
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_argparse_docstring_is_not_moved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cli.py")
            body = " ".join(["word"] * 450)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write('"""' + body + '\n"""\nimport argparse\nprint(argparse.ArgumentParser(description=__doc__))\n')
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_package_doc_is_not_moved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "doc.go")
            body = " ".join(["word"] * 450)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("// Package x does things.\n//\n// " + body + "\npackage x\n")
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_go_block_package_doc_is_not_moved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "doc.go")
            body = " ".join(["word"] * 450)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("/*\n * Package x does things.\n *\n * " + body + "\n */\npackage x\n")
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_python_cli_docstring_after_license_header_is_not_moved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "cli.py")
            body = " ".join(["word"] * 450)
            header = "#!/usr/bin/env python3\n# MIT\n# Acme Corp\n# All terms apply\n\n"
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(header + '"""' + body + '\n"""\nimport argparse\nargparse.ArgumentParser(description=__doc__)\n')
            rows = self.findings(path)
            self.assertEqual([r[0] for r in rows], ["severe"])

    def test_short_run_not_flagged_by_block_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "short.py")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# " + "a" * 85 + "\n# " + "b" * 85 + "\n# " + "c" * 85 + "\nx = 1\n")
            self.assertEqual(self.findings(path), [])

    def test_tracked_only_honors_default_and_custom_excludes(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            for rel in ("vendor/lib.go", "mygen/gen.go", "src/ok.go"):
                full = os.path.join(tmp, rel)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8") as fh:
                    fh.write("package x\n")
            subprocess.run(["git", "-C", tmp, "add", "."], check=True)
            files = list(self.mod.iter_files([tmp], self.mod.DEFAULT_EXCLUDES | {"mygen"}, True))
            self.assertEqual([os.path.relpath(f, tmp) for f in files], [os.path.join("src", "ok.go")])

    def test_fingerprint_is_stable_across_line_shifts(self):
        a = self.mod.fingerprint("x.go", "run", "one\n  two")
        b = self.mod.fingerprint("x.go", "run", "one two")
        self.assertEqual(a, b)
        self.assertNotEqual(a, self.mod.fingerprint("y.go", "run", "one two"))


class RenderTest(unittest.TestCase):
    def test_every_format_ignores_the_fingerprint_column(self):
        mod = load_module()
        row = mod.Finding(
            level=mod.Level.MOVE, lang="go", kind="run", start=1, end=30, chars=2100,
            path="x.go", preview="preview", fingerprint="fingerprint",
        )
        for fmt in ("text", "md", "tsv"):
            self.assertIn("x.go", mod.render([row], fmt))


class BaselineTest(unittest.TestCase):
    def test_round_trip_suppresses_everything(self):
        with tempfile.TemporaryDirectory() as tmp:
            baseline = os.path.join(tmp, "baseline.txt")
            write = subprocess.run(
                [sys.executable, SCRIPT, "--root", FIXTURES, "--format", "tsv",
                 "--write-baseline", baseline],
                capture_output=True, text=True, check=True,
            )
            self.assertIn("wrote", write.stderr)
            with open(baseline, encoding="utf-8") as fh:
                self.assertTrue(fh.readline().startswith("# comment-hygiene baseline"))

            run = subprocess.run(
                [sys.executable, SCRIPT, "--root", FIXTURES, "--format", "tsv",
                 "--baseline", baseline, "--fail-on", "warn"],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("baselined", run.stderr)
            self.assertEqual(len(run.stdout.strip().splitlines()), 1, run.stdout)


if __name__ == "__main__":
    unittest.main()
