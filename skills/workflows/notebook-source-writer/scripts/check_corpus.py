#!/usr/bin/env python3
"""Validate a NotebookLM source corpus against the notebook-source-writer convention.

Read-only. Stdlib only. Exit code 1 when any error is found.

  check_corpus.py [corpus-dir] [--repo ROOT] [--max-words N] [--strict]
"""

import argparse
import re
import sys
from pathlib import Path

FENCE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
INLINE_CODE = re.compile(r"`([^`]+)`")
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CITATION = re.compile(r"^([A-Za-z0-9_.@+/-]+):(\d+)(?:-(\d+))?$")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
NUMBERED = re.compile(r"^(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
COMMIT = re.compile(r"^[0-9a-f]{7,40}$")
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX)\b")
IGNORED_LINKS = ("http://", "https://", "mailto:", "#", "/")

REQUIRED_SECTIONS = [
    ("why it matters", ("why it matters", "why this exists")),
    ("glossary", ("glossary",)),
    ("mechanism", ("how it works", "the pipeline", "how the pipeline", "walk through")),
    ("non-obvious details", ("non-obvious", "non obvious")),
    ("recap", ("recap",)),
]


def parse_frontmatter(text):
    """Return (dict, body) for a leading ---/--- block, or (None, text)."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    meta = {}
    last = None
    for line in text[4:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            last = None
            continue
        item = re.match(r"^\s*-\s+(.*)$", line)
        if item and last is not None:
            if not isinstance(meta[last], list):
                meta[last] = []
            meta[last].append(item.group(1).strip().strip("'\""))
            continue
        if ":" not in line:
            last = None
            continue
        key, _, value = line.partition(":")
        value = re.sub(r"\s+#.*$", "", value).strip()
        if value.startswith("[") and value.endswith("]"):
            inner = value[1:-1].strip()
            value = [v.strip().strip("'\"") for v in inner.split(",")] if inner else []
        elif value:
            value = value.strip("'\"")
        else:
            value = []
        last = key.strip()
        meta[last] = value
    return meta, text[end + 4 :]


def strip_fences(text):
    """Blank fenced code blocks, keeping line count stable."""
    return FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)


def headings_of(text):
    found = []
    for line in strip_fences(text).splitlines():
        match = HEADING.match(line)
        if match:
            found.append((len(match.group(1)), match.group(2).strip()))
    return found


class Checker:
    def __init__(self, corpus, repo, max_words):
        self.corpus = corpus
        self.repo = repo
        self.max_words = max_words
        self.findings = []
        self.docs = {}
        self.line_counts = {}

    def add(self, level, path, msg):
        self.findings.append((level, path, msg))

    def rel(self, path):
        try:
            return path.relative_to(Path.cwd()).as_posix()
        except ValueError:
            return path.as_posix()

    def line_count(self, path):
        if path not in self.line_counts:
            try:
                self.line_counts[path] = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError:
                self.line_counts[path] = 0
        return self.line_counts[path]

    def check_citation(self, doc, token):
        match = CITATION.match(token)
        if not match:
            return
        target, start, end = match.group(1), int(match.group(2)), match.group(3)
        if "/" not in target and "." not in target:
            return
        if target.startswith(("/", "~")) or any(ch in target for ch in "*?<> "):
            return
        path = (self.repo / target).resolve()
        if not path.is_file():
            self.add("error", doc, f"citation target not found: {token}")
            return
        lines = self.line_count(path)
        last = int(end) if end else start
        if start < 1 or last < start or last > lines:
            self.add("error", doc, f"citation out of range ({lines} lines): {token}")

    def check_links(self, doc, text):
        for match in LINK.finditer(strip_fences(text)):
            target = match.group(1)
            if target.startswith(IGNORED_LINKS) or "://" in target:
                continue
            target = target.split("#", 1)[0]
            if not target:
                continue
            resolved = (doc.parent / target).resolve()
            if not resolved.exists():
                self.add("error", doc, f"broken link: {target}")

    def check_citations(self, doc, text):
        for line in strip_fences(text).splitlines():
            for match in INLINE_CODE.finditer(line):
                self.check_citation(doc, match.group(1).strip())

    def check_doc(self, doc):
        text = doc.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(text)
        if meta is None:
            self.add("error", doc, "missing frontmatter")
            return None
        for key in ("title", "order", "source_commit"):
            if key not in meta or meta[key] in ("", []):
                self.add("error", doc, f"frontmatter missing {key}")
        title = meta.get("title") if isinstance(meta.get("title"), str) else ""
        order = None
        raw_order = meta.get("order")
        if isinstance(raw_order, str):
            try:
                order = int(raw_order)
            except ValueError:
                self.add("error", doc, "frontmatter order must be an integer")
        elif raw_order not in (None, ""):
            self.add("error", doc, "frontmatter order must be an integer")
        commit = meta.get("source_commit") if isinstance(meta.get("source_commit"), str) else ""
        if commit and not COMMIT.match(commit):
            self.add("warn", doc, "source_commit does not look like a commit hash")

        heads = headings_of(body)
        h1 = next((h[1] for h in heads if h[0] == 1), None)
        if h1 is None:
            self.add("error", doc, "missing H1 title")
        elif title and h1.strip() != title.strip():
            self.add("error", doc, f"H1 does not match frontmatter title: {h1!r}")
        elif not title:
            self.add("error", doc, "frontmatter title is empty")

        if order is not None:
            match = NUMBERED.match(doc.name)
            if match:
                if int(match.group(1)) != order:
                    self.add("error", doc, f"filename prefix {match.group(1)} does not match order {order}")
            elif doc.name != "00-overview.md":
                self.add("warn", doc, "filename should be NN-slug.md")

        plain = strip_fences(body)
        words = len(plain.split())
        if words > self.max_words:
            self.add("error", doc, f"{words} words exceeds budget {self.max_words}")
        if words < 300:
            self.add("warn", doc, f"{words} words is short for a source doc")

        for marker in PLACEHOLDER.findall(plain):
            self.add("error", doc, f"placeholder marker left in doc: {marker}")

        lowered = [h[1].lower() for h in heads if h[0] >= 2]
        for label, variants in REQUIRED_SECTIONS:
            if not any(any(v in heading for v in variants) for heading in lowered):
                self.add("warn", doc, f"missing recommended section: {label}")

        self.check_citations(doc, body)
        self.check_links(doc, body)
        return {"order": order, "commit": commit}

    def run(self):
        if not self.corpus.is_dir():
            return 2
        prompts = self.corpus / "PROMPTS.md"
        if not (self.corpus / "00-overview.md").is_file():
            self.add("error", self.corpus / "00-overview.md", "missing 00-overview.md")
        if not prompts.is_file():
            self.add("error", prompts, "missing PROMPTS.md")
        else:
            text = prompts.read_text(encoding="utf-8", errors="replace").lower()
            if "video" not in text:
                self.add("warn", prompts, "PROMPTS.md has no video overview prompt")
            if "audio" not in text:
                self.add("warn", prompts, "PROMPTS.md has no audio overview prompt")
        orders = {}
        commits = set()
        for doc in sorted(self.corpus.glob("*.md")):
            if doc.name == "PROMPTS.md":
                continue
            info = self.check_doc(doc)
            self.docs[doc] = info
            if not info:
                continue
            order = info["order"]
            if order is not None:
                if order in orders:
                    self.add("error", doc, f"duplicate order {order} (also in {orders[order].name})")
                else:
                    orders[order] = doc
            if info["commit"]:
                commits.add(info["commit"])
        if len(commits) > 1:
            self.add("warn", self.corpus, f"docs disagree on source_commit: {', '.join(sorted(commits))}")
        return 0

    def report(self, strict):
        for level, path, msg in sorted(self.findings, key=lambda f: (f[1].as_posix(), f[0], f[2])):
            print(f"{level.upper():5} {self.rel(path)}: {msg}")
        errors = sum(1 for f in self.findings if f[0] == "error")
        warns = len(self.findings) - errors
        print(f"{len(self.docs)} docs, {errors} errors, {warns} warnings", file=sys.stderr)
        if errors or (strict and warns):
            return 1
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("corpus", nargs="?", default="docs/learning")
    parser.add_argument("--repo", default=".", help="repository root that citations resolve against")
    parser.add_argument("--max-words", type=int, default=2500)
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()
    corpus = Path(args.corpus).resolve()
    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"not a directory: {repo}", file=sys.stderr)
        return 2
    if not corpus.is_dir():
        print(f"not a directory: {corpus}", file=sys.stderr)
        return 2
    checker = Checker(corpus, repo, args.max_words)
    code = checker.run()
    if code:
        return code
    return checker.report(args.strict)


if __name__ == "__main__":
    sys.exit(main())
