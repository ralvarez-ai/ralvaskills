import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "docs_lint.py"


def run_lint(docs_dir: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(docs_dir), *args],
        capture_output=True,
        text=True,
    )


def write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def doc_text(
    *,
    status: str = "active",
    project: str = "demo",
    doc_date: str | None = None,
    related: str = "[]",
    body: str = "# Title\n\nBody text.\n",
) -> str:
    when = doc_date if doc_date is not None else date.today().isoformat()
    lines = ["---", f"status: {status}", f"project: {project}", f"date: {when}"]
    if related is not None:
        lines.append(f"related: {related}")
    lines.append("---")
    return "\n".join(lines) + "\n\n" + body


def adr_text(
    *,
    adr: int,
    status: str = "accepted",
    project: str = "demo",
    doc_date: str = "2026-01-01",
    supersedes: str | None = None,
    superseded_by: str | None = None,
) -> str:
    lines = ["---", f"adr: {adr}", f"status: {status}", f"project: {project}", f"date: {doc_date}"]
    if supersedes is not None:
        lines.append(f"supersedes: {supersedes}")
    if superseded_by is not None:
        lines.append(f"superseded_by: {superseded_by}")
    lines.append("---")
    return "\n".join(lines) + f"\n\n# ADR {adr}\n"


class TestDocsLint(unittest.TestCase):
    def test_missing_directory_exits_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_lint(Path(tmp) / "nope")
        self.assertEqual(res.returncode, 2)
        self.assertIn("not a directory", res.stderr)

    def test_valid_minimal_tree_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(
                root / "README.md",
                "# Docs\n\n- [Plan](plans/2026-01-01-init.md)\n- [Guide](guides/setup.md)\n",
            )
            write_file(root / "plans/2026-01-01-init.md", doc_text())
            write_file(root / "guides/setup.md", doc_text(status="done"))
            write_file(root / "adr/0001-first.md", adr_text(adr=1))
            write_file(root / "templates/note.md", "# Template without frontmatter\n")

            res = run_lint(root)

        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertEqual(res.stdout, "")
        self.assertIn("0 errors, 0 warnings", res.stderr)

    def test_standard_frontmatter_and_filename_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            old_date = (date.today() - timedelta(days=90)).isoformat()
            write_file(
                root / "README.md",
                "\n".join([
                    "# Docs",
                    "[a](plans/no-date.md)",
                    "[b](guides/2026-01-01-dated.md)",
                    "[c](plans/2026-01-01-missing-fm.md)",
                    "[d](plans/2026-01-01-bad-fields.md)",
                ]),
            )
            write_file(root / "plans/no-date.md", doc_text(status="draft", doc_date=old_date))
            write_file(root / "guides/2026-01-01-dated.md", doc_text(related=None))
            write_file(root / "plans/2026-01-01-missing-fm.md", "# No FM\n")
            write_file(
                root / "plans/2026-01-01-bad-fields.md",
                "---\nstatus: bogus\ndate: 01-02-2026\nrelated: []\n---\n\n# Bad\n",
            )

            res = run_lint(root)
            relaxed = run_lint(root, "--max-draft-days", "120")

        self.assertEqual(res.returncode, 1)
        self.assertIn("missing frontmatter", res.stdout)
        self.assertIn("frontmatter missing 'project'", res.stdout)
        self.assertIn("status 'bogus' not in", res.stdout)
        self.assertIn("date '01-02-2026' is not YYYY-MM-DD", res.stdout)
        self.assertIn("frontmatter missing 'related'", res.stdout)
        self.assertIn("draft for 90 days", res.stdout)
        self.assertIn("filename should start with YYYY-MM-DD-", res.stdout)
        self.assertIn("living doc: filename should not carry a date", res.stdout)
        self.assertNotIn("draft for 90 days", relaxed.stdout)

    def test_links_related_orphans_and_code_stripping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(
                root / "README.md",
                "# Docs\n\n[linked](guides/linked.md)\n",
            )
            body = (
                "# Linked\n\n"
                "[ext](https://example.com) [mail](mailto:a@b.c) [sec](#local)\n"
                "Inline `[skip](missing-inline.md)`.\n\n"
                "```markdown\n[skip](missing-fence.md)\n```\n\n"
                "~~~\n[skip](missing-tilde.md)\n~~~\n\n"
                "[broken](missing-real.md)\n"
            )
            write_file(root / "guides/linked.md", doc_text(related="['nope.md']", body=body))
            write_file(root / "guides/orphan.md", doc_text())

            res = run_lint(root)

        self.assertEqual(res.returncode, 1)
        self.assertIn("broken link: missing-real.md", res.stdout)
        self.assertIn("related path not found: nope.md", res.stdout)
        self.assertIn("guides/orphan.md: orphan: no doc links to it", res.stdout)
        self.assertNotIn("missing-inline.md", res.stdout)
        self.assertNotIn("missing-fence.md", res.stdout)
        self.assertNotIn("missing-tilde.md", res.stdout)

    def test_yaml_comments_lists_title_hash_and_crlf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(root / "README.md", "# Docs\n\n[a](guides/a.md) [b](guides/b.md)\n")
            crlf_doc = (
                "---\r\n"
                "status: active # inline comment\r\n"
                "project: 'demo #1'\r\n"
                "date: 2026-01-01\r\n"
                "title: Issue #42 title\r\n"
                "related: ['guides/b.md', \"guides/a.md\"]\r\n"
                "---\r\n\r\n# A\r\n"
            )
            (root / "guides/a.md").parent.mkdir(parents=True, exist_ok=True)
            (root / "guides/a.md").write_bytes(crlf_doc.encode("utf-8"))
            write_file(
                root / "guides/b.md",
                "---\nstatus: done\nproject: demo\ndate: 2026-01-01\nrelated:\n  - guides/a.md\n---\n\n# B\n",
            )

            res = run_lint(root)

        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("0 errors, 0 warnings", res.stderr)

    def test_adr_validation_and_supersession(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(root / "adr/0001-one.md", adr_text(adr=1, status="superseded", superseded_by="[2]"))
            write_file(root / "adr/0002-two.md", adr_text(adr=2, supersedes="[1]"))
            write_file(root / "adr/0004-four.md", adr_text(adr=4, status="accepted", superseded_by="[99]"))
            write_file(root / "adr/sub/0005-sub.md", adr_text(adr=5))
            write_file(root / "adr/BadName.md", adr_text(adr=6))
            write_file(root / "adr/0007-mismatch.md", adr_text(adr=9))
            write_file(root / "adr/0008-empty.md", adr_text(adr=8, status="superseded"))
            write_file(root / "adr/0008-dup.md", adr_text(adr=8, status="proposed"))

            res = run_lint(root)

        self.assertEqual(res.returncode, 1)
        self.assertIn("gap in ADR numbering: 3 is missing", res.stdout)
        self.assertIn("ADR must live directly under adr/", res.stdout)
        self.assertIn("ADR filename must be NNNN-slug.md", res.stdout)
        self.assertIn("frontmatter adr '9' != filename 7", res.stdout)
        self.assertIn("duplicate ADR number 8", res.stdout)
        self.assertIn("status superseded but superseded_by is empty", res.stdout)
        self.assertIn("superseded_by set but status is not superseded", res.stdout)
        self.assertIn("superseded_by unknown ADR 99", res.stdout)
        self.assertNotIn("0001-one.md", res.stdout)
        self.assertNotIn("0002-two.md", res.stdout)

    def test_adr_asymmetric_supersedes_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(root / "adr/0001-one.md", adr_text(adr=1, status="accepted"))
            write_file(root / "adr/0002-two.md", adr_text(adr=2, supersedes="[1]"))

            res = run_lint(root)

        self.assertEqual(res.returncode, 1)
        self.assertIn("must be superseded_by 2 with status superseded", res.stdout)

    def test_backlog_queue_wip_limits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(
                root / "backlog/queue.md",
                "# Backlog\n\n## Doing\n- [ ] a\n- [ ] b\n- [ ] c\n\n## Next\n"
                + "".join(f"- [ ] n{i}\n" for i in range(6)),
            )
            write_file(
                root / "backlog/done/2026-01.md",
                "# Done\n\n## Doing\n- [ ] a\n- [ ] b\n- [ ] c\n",
            )
            write_file(
                root / "backlog/inbox.md",
                "# Inbox\n\n## Doing\n- [ ] a\n- [ ] b\n- [ ] c\n",
            )

            res = run_lint(root)

        self.assertEqual(res.returncode, 0)
        self.assertIn("Doing has 3 items (limit 2)", res.stdout)
        self.assertIn("Next has 6 items (limit 5)", res.stdout)
        self.assertNotIn("done/2026-01.md", res.stdout)
        self.assertNotIn("inbox.md", res.stdout)

    def test_backlog_item_layout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(
                root / "backlog/project.md",
                "---\nslug: demo\nname: Demo\nsections: [core, cli]\n---\n\n# Demo\n",
            )
            write_file(
                root / "backlog/pending/abc123-good.md",
                "---\ntitle: Good\npriority: p1\nsection: core\nrelated: [other#def456]\n---\n\nBody.\n",
            )
            write_file(
                root / "backlog/archive/def456-dropped.md",
                "---\ntitle: Dropped\npriority: p3\nsection: cli\nresolution: dropped\n---\n",
            )
            write_file(
                root / "backlog/active/BAD-name.md",
                "---\ntitle: Bad\npriority: p9\nsection: nope\nstatus: open\n---\n",
            )
            write_file(
                root / "backlog/pending/abc123-dup.md",
                "---\ntitle: Dup\npriority: p2\nsection: core\nblocked_by: [abc123, zzz999]\n---\n",
            )
            write_file(
                root / "backlog/done/ghi789-badres.md",
                "---\ntitle: BadRes\npriority: p0\nsection: cli\nresolution: dropped\n---\n",
            )
            write_file(root / "backlog/stray.md", "# Stray\n")
            write_file(root / "backlog/inbox.md", "# Inbox\n")

            res = run_lint(root)

        self.assertEqual(res.returncode, 1)
        self.assertIn("item filename must be <id>-<slug>.md", res.stdout)
        self.assertIn("frontmatter must not carry 'status'", res.stdout)
        self.assertIn("priority 'p9' not in", res.stdout)
        self.assertIn("section 'nope' not in project.md sections", res.stdout)
        self.assertIn("duplicate backlog item id 'abc123'", res.stdout)
        self.assertIn("blocked_by: item cannot reference itself (abc123)", res.stdout)
        self.assertIn("blocked_by: local item 'zzz999' not found", res.stdout)
        self.assertIn("'resolution: dropped' is the only allowed value, and only in archive/", res.stdout)
        self.assertIn("unexpected entry in an item-layout backlog: stray.md", res.stdout)
        self.assertNotIn("def456-dropped.md", res.stdout)
        self.assertNotIn("inbox.md", res.stdout)

    def test_backlog_project_missing_fields(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(root / "backlog/project.md", "---\nsections: []\n---\n")

            res = run_lint(root)

        self.assertEqual(res.returncode, 1)
        self.assertIn("frontmatter missing 'slug'", res.stdout)
        self.assertIn("frontmatter missing 'name'", res.stdout)
        self.assertIn("frontmatter needs a non-empty 'sections' list", res.stdout)

    def test_index_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "docs"
            write_file(root / "guides/setup.md", doc_text(doc_date="2026-02-03", body="# Setup Guide\n"))
            write_file(root / "templates/t.md", doc_text(body="# Ignored Template\n"))

            res = run_lint(root, "--index")

        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("## guides/", res.stdout)
        self.assertIn("| 2026-02-03 | [Setup Guide](guides/setup.md) | active |", res.stdout)
        self.assertNotIn("templates/", res.stdout)


if __name__ == "__main__":
    unittest.main()
