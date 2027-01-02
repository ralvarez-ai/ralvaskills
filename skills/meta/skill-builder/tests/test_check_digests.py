import subprocess
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "assets" / "check-digests.sh"


def run_check(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPT), *args],
        capture_output=True,
        text=True,
    )


def make_skill(root: Path, rel: str, digest: str | bytes | None) -> Path:
    skill_dir = root / rel
    skill_dir.mkdir(parents=True, exist_ok=True)
    (skill_dir / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    if digest is not None:
        p = skill_dir / "DIGEST.md"
        if isinstance(digest, bytes):
            p.write_bytes(digest)
        else:
            p.write_text(digest, encoding="utf-8")
    return skill_dir


def valid_digest(name: str, extra_lines: int = 1) -> str:
    body = [f"Line {i}" for i in range(extra_lines)]
    body.append(f"Full guide: invoke the {name} skill.")
    return "\n".join(body) + "\n"


class TestCheckDigests(unittest.TestCase):
    def test_missing_root_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_check(str(Path(tmp) / "nope"))
        self.assertEqual(res.returncode, 1)
        self.assertIn("Skills root directory not found", res.stderr)

    def test_empty_root_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_check(tmp)
        self.assertEqual(res.returncode, 1)
        self.assertIn("No SKILL.md files found", res.stderr)

    def test_valid_tree_and_wt_exclusion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_skill(root, "domain/alpha", valid_digest("alpha"))
            # Inside .wt/ without DIGEST.md must be ignored.
            make_skill(root, ".wt/tmp-branch/beta", None)

            res = run_check(str(root))

        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("Every skill has a valid DIGEST.md", res.stdout)

    def test_missing_digest_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_skill(root, "domain/alpha", None)

            res = run_check(str(root))

        self.assertEqual(res.returncode, 1)
        self.assertIn("Missing DIGEST.md", res.stdout)

    def test_line_limit_counts_non_blank_lines_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 39 body lines + 1 pointer line = 40 non-blank lines, with blanks between.
            lines = [f"L{i}\n" for i in range(39)]
            ok_text = "\n".join(lines) + "\nFull guide: invoke the exact skill.\n"
            make_skill(root, "domain/exact", ok_text)
            self.assertEqual(run_check(str(root)).returncode, 0)

            make_skill(root, "domain/too-many", valid_digest("too-many", extra_lines=40))
            res = run_check(str(root))

        self.assertEqual(res.returncode, 1)
        self.assertIn("DIGEST.md has 41 non-blank lines (max 40)", res.stdout)

    def test_byte_limit_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pointer = "Full guide: invoke the sized skill.\n"
            pad = 3200 - len(pointer) - 1
            make_skill(root, "domain/sized", "a" * pad + "\n" + pointer)
            self.assertEqual(run_check(str(root)).returncode, 0)

            make_skill(root, "domain/sized", "a" * (pad + 1) + "\n" + pointer)
            res = run_check(str(root))

        self.assertEqual(res.returncode, 1)
        self.assertIn("DIGEST.md is 3201 bytes (max 3200", res.stdout)

    def test_frontmatter_and_code_fence_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_skill(root, "domain/fm", b"---\r\ntitle: x\r\n---\r\nFull guide: invoke the fm skill.\r\n")
            make_skill(root, "domain/fence", "Summary\n  ```bash\necho hi\n  ```\nFull guide: invoke the fence skill.\n")

            res = run_check(str(root))

        self.assertEqual(res.returncode, 1)
        self.assertIn("must not carry frontmatter", res.stdout)
        self.assertIn("must not contain triple-backtick code fences", res.stdout)

    def test_pointer_line_and_crlf_handling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_skill(root, "domain/good", b"Body\r\nFull guide: invoke the good skill.\r\n\r\n")
            self.assertEqual(run_check(str(root)).returncode, 0)

            make_skill(root, "domain/bad", "Body\nFull guide: invoke the wrong skill.\n")
            res = run_check(str(root))

        self.assertEqual(res.returncode, 1)
        self.assertIn("must end with 'Full guide: invoke the bad skill.'", res.stdout)


if __name__ == "__main__":
    unittest.main()
