import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_corpus.py"


def run_check(corpus: Path, repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(corpus), "--repo", str(repo), *args],
        capture_output=True,
        text=True,
    )


def write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def filler(words: int = 320) -> str:
    return " ".join(["word"] * words)


def overview_doc(commit: str = "abcdef1", body_extra: str = "") -> str:
    return (
        f"---\ntitle: Overview\norder: 0\nsource_commit: {commit}\nrelated: []\n---\n\n"
        "# Overview\n\n"
        "## Why it matters\n\n"
        f"{filler(120)}\n\n"
        "## Glossary\n\n"
        f"{filler(80)}\n\n"
        "## What we did not verify\n\n"
        f"{filler(60)}\n\n"
        "## Recap\n\n"
        f"{filler(60)}\n"
        f"{body_extra}"
    )


def topic_doc(order: int = 1, title: str = "Pipeline", commit: str = "abcdef1", extra: str = "") -> str:
    return (
        f"---\ntitle: {title}\norder: {order}\nsource_commit: {commit}\nrelated: []\n---\n\n"
        f"# {title}\n\n"
        "## Why it matters\n\n"
        f"{filler(60)}\n\n"
        "## Glossary\n\n"
        f"{filler(60)}\n\n"
        "## How it works\n\n"
        f"{filler(60)}\n\n"
        "## Non-obvious details\n\n"
        f"{filler(60)}\n\n"
        "## What we did not verify\n\n"
        f"{filler(40)}\n\n"
        "## Recap\n\n"
        f"{filler(40)}\n"
        f"{extra}"
    )


PROMPTS_OK = "# Prompts\n\n## Video overview\nExplain it.\n\n## Audio overview\nDiscuss it.\n"


def git(repo: Path, *args: str) -> str:
    env = {
        **os.environ,
        "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_AUTHOR_NAME": "Test",
        "GIT_AUTHOR_EMAIL": "test@example.com",
        "GIT_COMMITTER_NAME": "Test",
        "GIT_COMMITTER_EMAIL": "test@example.com",
    }
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        env=env,
    )
    if res.returncode != 0:
        raise AssertionError(f"git {args} failed ({res.returncode}): {res.stderr or res.stdout}")
    return res.stdout.strip()


class TestCheckCorpus(unittest.TestCase):
    def test_missing_dirs_exit_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            corpus = base / "corpus"
            repo = base / "repo"
            repo.mkdir()
            self.assertEqual(run_check(corpus, repo).returncode, 2)
            corpus.mkdir()
            self.assertEqual(run_check(corpus, base / "missing-repo").returncode, 2)

    def test_valid_corpus_with_git_commit_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            write_file(repo / "src/app.py", "line1\nline2\nline3\nline4\n")
            git(repo, "init", "-b", "main")
            git(repo, "config", "user.email", "test@example.com")
            git(repo, "config", "user.name", "Test")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "init")
            sha = git(repo, "rev-parse", "--short=7", "HEAD")

            corpus = base / "corpus"
            write_file(corpus / "00-overview.md", overview_doc(commit=sha))
            write_file(
                corpus / "01-pipeline.md",
                topic_doc(commit=sha, extra="\nSee `src/app.py:2-4` and [overview](00-overview.md).\n"),
            )
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)

            res = run_check(corpus, repo, "--strict")

        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("2 docs, 0 errors, 0 warnings", res.stderr)

    def test_missing_required_files_and_prompts_warnings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            corpus = base / "corpus"
            corpus.mkdir()

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 1)
        self.assertIn("missing 00-overview.md", res.stdout)
        self.assertIn("missing PROMPTS.md", res.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            corpus = base / "corpus"
            write_file(corpus / "00-overview.md", overview_doc())
            write_file(corpus / "PROMPTS.md", "# Prompts\nNothing here.\n")

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 0)
        self.assertIn("PROMPTS.md has no video overview prompt", res.stdout)
        self.assertIn("PROMPTS.md has no audio overview prompt", res.stdout)

    def test_frontmatter_h1_order_and_filename_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            corpus = base / "corpus"
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)
            write_file(corpus / "00-overview.md", "# No Frontmatter\n")
            write_file(
                corpus / "01-wrong.md",
                "---\ntitle: Right\norder: abc\nsource_commit: notasha\n---\n\n# Wrong H1\n",
            )
            write_file(corpus / "02-mismatch.md", topic_doc(order=3, commit="abcdef1"))
            write_file(corpus / "04-dup.md", topic_doc(order=3, commit="1234567"))
            write_file(corpus / "notes.md", topic_doc(order=5, commit="1234567"))

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 1)
        self.assertIn("missing frontmatter", res.stdout)
        self.assertIn("frontmatter order must be an integer", res.stdout)
        self.assertIn("source_commit does not look like a commit hash", res.stdout)
        self.assertIn("H1 does not match frontmatter title", res.stdout)
        self.assertIn("filename prefix 02 does not match order 3", res.stdout)
        self.assertIn("duplicate order 3", res.stdout)
        self.assertIn("filename should be NN-slug.md", res.stdout)
        self.assertIn("docs disagree on source_commit", res.stdout)

    def test_word_budget_placeholders_and_lang_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            repo.mkdir()
            corpus = base / "corpus"
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)
            write_file(
                corpus / "00-overview.md",
                "---\ntitle: Resumen\norder: 0\nsource_commit: abcdef1\n---\n\n"
                "# Resumen\n\n## Seccion\n\n"
                + filler(40)
                + " TODO fix this and skip `FIXME`.\n\n```\nTBD\n```\n",
            )

            en_res = run_check(corpus, repo, "--max-words", "30")
            es_res = run_check(corpus, repo, "--lang", "es")
            strict_res = run_check(corpus, repo, "--lang", "es", "--strict")

        self.assertEqual(en_res.returncode, 1)
        self.assertIn("exceeds budget 30", en_res.stdout)
        self.assertIn("is short for a source doc", en_res.stdout)
        self.assertIn("placeholder marker left in doc: TODO", en_res.stdout)
        self.assertNotIn("placeholder marker left in doc: FIXME", en_res.stdout)
        self.assertNotIn("placeholder marker left in doc: TBD", en_res.stdout)
        self.assertIn("missing recommended section: glossary", en_res.stdout)
        self.assertNotIn("missing recommended section:", es_res.stdout)
        self.assertEqual(strict_res.returncode, 1)
        self.assertEqual(es_res.returncode, 1)

    def test_citations_working_tree_and_non_code_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            write_file(repo / "pkg/mod.py", "a\nb\nc\n")
            corpus = base / "corpus"
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)
            extra = (
                "\n`pkg/mod.py:1-3` ok. "
                "`pkg/mod.py:4` bad. "
                "`pkg/missing.py:1` bad. "
                "`../outside.py:1` bad. "
                "`api.internal:8080` `127.0.0.1:5432` `ghcr.io/org/app:1` skip. "
                "`example.com:1-2` range-checked.\n\n"
                "```\n`pkg/ignored.py:99`\n```\n"
            )
            write_file(corpus / "00-overview.md", overview_doc(body_extra=extra))

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 1)
        self.assertIn("not found in repo; validating against working tree", res.stdout)
        self.assertIn("citation out of range (3 lines): pkg/mod.py:4", res.stdout)
        self.assertIn("citation target not found: pkg/missing.py:1", res.stdout)
        self.assertIn("citation escapes repo root: ../outside.py:1", res.stdout)
        self.assertIn("citation target not found: example.com:1-2", res.stdout)
        self.assertNotIn("api.internal:8080", res.stdout)
        self.assertNotIn("127.0.0.1:5432", res.stdout)
        self.assertNotIn("ghcr.io/org/app:1", res.stdout)
        self.assertNotIn("pkg/ignored.py:99", res.stdout)

    def test_citation_uses_git_commit_snapshot_not_working_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            target = write_file(repo / "a.txt", "one\ntwo\n")
            git(repo, "init", "-b", "main")
            git(repo, "config", "user.email", "test@example.com")
            git(repo, "config", "user.name", "Test")
            git(repo, "add", ".")
            git(repo, "commit", "-m", "init")
            sha = git(repo, "rev-parse", "--short=7", "HEAD")

            # Expand working tree file after commit; commit still has 2 lines.
            target.write_text("one\ntwo\nthree\nfour\n", encoding="utf-8")

            corpus = base / "corpus"
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)
            write_file(corpus / "00-overview.md", overview_doc(commit=sha, body_extra="\n`a.txt:3`\n"))

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 1)
        self.assertIn("citation out of range (2 lines): a.txt:3", res.stdout)

    def test_related_and_markdown_links(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            repo = base / "repo"
            write_file(repo / "README.md", "repo readme\n")
            corpus = base / "corpus"
            write_file(corpus / "PROMPTS.md", PROMPTS_OK)
            body = (
                "\n[ok](PROMPTS.md) [ext](https://example.com) [abs](/abs/path) [sec](#top)\n"
                "`[skip](missing-code.md)` [bad](missing-link.md)\n"
            )
            doc = (
                "---\ntitle: Overview\norder: 0\nsource_commit: abcdef1\n"
                "related: [../repo/README.md, missing-rel.md, ../../escape.md]\n---\n\n"
                "# Overview\n\n## Why it matters\n"
                + filler(100)
                + "\n## Glossary\n"
                + filler(80)
                + "\n## What we did not verify\n"
                + filler(70)
                + "\n## Recap\n"
                + filler(70)
                + body
            )
            write_file(corpus / "00-overview.md", doc)

            res = run_check(corpus, repo)

        self.assertEqual(res.returncode, 1)
        self.assertIn("related path not found: missing-rel.md", res.stdout)
        self.assertIn("related path escapes repo/corpus: ../../escape.md", res.stdout)
        self.assertIn("broken link: missing-link.md", res.stdout)
        self.assertNotIn("missing-code.md", res.stdout)


if __name__ == "__main__":
    unittest.main()
