#!/usr/bin/env python3
"""Find and strip decorative separator runs from comments.

A separator comment is decoration, not content:

    "# -- recording ----------"
    "// ===== Investments ====="
    "/* ---- states ---- */"
    "<!-- ===== MOTOR ===== -->"

The label carries the meaning; the run carries none. This script keeps the
label and drops the run, and deletes a comment line that held nothing else.
It never touches a directive, a license header or a line with code on it.

Separator run: three or more of ``- = _ ~ * #`` or three or more box-drawing
characters, adjacent to whitespace or a line edge. That guard is what leaves
ASCII art such as ``+----+`` alone.

Usage:
  python3 strip_separators.py --root . --tracked-only        # report only
  python3 strip_separators.py --root . --tracked-only --fix  # rewrite

Exit status is 1 when findings remain in check mode, 0 otherwise.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from enum import StrEnum
from typing import Final, Iterator, NamedTuple, Sequence

SEP_CHARS: Final = r"\-=_~*#\u2500-\u257f"
EDGE: Final = re.compile(rf"^[\s{SEP_CHARS}]+|[\s{SEP_CHARS}]+$")
RUN: Final = re.compile(rf"(^|\s)[{SEP_CHARS}]{{3,}}(?=$|\s)")
BOX: Final = re.compile(r"(^|\s)[\u2500-\u257f]{3,}(?=$|\s)")

DIRECTIVE: Final = re.compile(
    r"^(?:!|go:|nolint|noqa|type:|@ts-|@jsx|eslint|prettier|biome-ignore|istanbul|"
    r"region|endregion|fmt:|pragma|vite-ignore|webpack|@preserve|@license|"
    r"sourceMappingURL)",
)

DEFAULT_EXCLUDES: Final = frozenset({
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "site-packages",
    "dist", "build", ".next", ".cache", "vendor", "third-party", "gen",
    "generated", "pb", "__pycache__", ".tox", "target", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".turbo", "out", ".wt", "coverage",
})

MAX_FILE_BYTES: Final = 2_000_000
SHORT_LABEL: Final = 40


class Family(StrEnum):
    """Comment syntax of a file, by extension."""

    HASH = "hash"
    SLASH = "slash"
    DASH = "dash"
    HTML = "html"


HASH_EXTENSIONS: Final = frozenset({
    ".py", ".sh", ".bash", ".zsh", ".yaml", ".yml", ".toml", ".rb", ".tf",
    ".hcl", ".ex", ".exs", ".ini", ".conf", ".pl", ".r", ".gradle", ".groovy",
    ".dockerfile", ".env",
})
SLASH_EXTENSIONS: Final = frozenset({
    ".go", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".css", ".scss",
    ".less", ".rs", ".c", ".h", ".cc", ".cpp", ".hpp", ".java", ".kt", ".php",
    ".swift", ".cs", ".dart", ".proto", ".vue", ".svelte",
})
DASH_EXTENSIONS: Final = frozenset({".sql", ".lua"})
HTML_EXTENSIONS: Final = frozenset({".html", ".xml"})


class Finding(NamedTuple):
    """One rewritten or deleted comment line."""

    line: int
    kind: str
    old: str
    new: str


@dataclass(frozen=True)
class ParsedLine:
    """One line of a multi-line block comment, split into its decoration and body."""

    raw: str
    indent: str
    star: bool
    body: str
    first: bool
    last: bool

    @classmethod
    def parse(cls, raw: str, index: int, count: int, family: Family) -> ParsedLine:
        opener, closer = _delimiters(family)
        line = raw.rstrip("\n")
        indent = re.match(r"^(\s*)", line).group(1)
        first, last = index == 0, index == count - 1
        body = line.strip()
        if first:
            body = body[len(opener):]
        if last and body.rstrip().endswith(closer):
            body = body.rstrip()[: -len(closer)]
        star = False
        if not first:
            match = re.match(r"\s*\*+\s?", body)
            if match and family == Family.SLASH:
                star = True
                body = body[match.end():]
        return cls(raw=raw, indent=indent, star=star, body=body, first=first, last=last)


def _delimiters(family: Family) -> tuple[str, str]:
    return ("/*", "*/") if family == Family.SLASH else ("<!--", "-->")


def _block_delimiters(block: Sequence[str]) -> tuple[str, str]:
    """An HTML file can hold CSS and JS comments inside its style/script tags."""
    return ("<!--", "-->") if block[0].lstrip().startswith("<!--") else ("/*", "*/")


def family(path: str) -> Family | None:
    ext = os.path.splitext(path)[1].lower()
    if ext in HASH_EXTENSIONS:
        return Family.HASH
    if ext in SLASH_EXTENSIONS:
        return Family.SLASH
    if ext in DASH_EXTENSIONS:
        return Family.DASH
    if ext in HTML_EXTENSIONS:
        return Family.HTML
    return None


def _without_runs(text: str) -> str:
    text = RUN.sub(lambda match: match.group(1), text)
    return BOX.sub(lambda match: match.group(1), text)


def has_separator(body: str) -> bool:
    return _without_runs(body) != body


def label_of(body: str) -> str:
    """The body with its separator runs and edge punctuation removed."""
    text = EDGE.sub("", _without_runs(body))
    return re.sub(r"\s{2,}", " ", text).strip()


def is_decoration(body: str) -> bool:
    """A run at the start, or a trailing run after a short label.

    A bare ``---`` inside a sentence ("after the closing --- of the YAML") is
    prose, not decoration, so a mid-sentence run never counts.
    """
    text = body.strip()
    if not text:
        return False
    if re.match(rf"[{SEP_CHARS}]{{3,}}(?=$|\s)", text) or re.match(r"[\u2500-\u257f]{3,}(?=$|\s)", text):
        return True
    if re.search(rf"(^|\s)[{SEP_CHARS}]{{3,}}$", text) or re.search(r"(^|\s)[\u2500-\u257f]{3,}$", text):
        return len(label_of(text)) <= SHORT_LABEL
    return False


def rewrite_line(line: str, family: str | Family) -> str | None:
    """Return the rewritten line, None to delete it, or the line unchanged."""
    raw = line.rstrip("\n")
    match = re.match(r"^(\s*)(//+|#+|--|;)(.*)$", raw)
    if match:
        indent, marker, body = match.groups()
        if family == Family.HASH and not marker.startswith("#"):
            return line
        if family == Family.DASH and marker != "--":
            return line
        if family == Family.SLASH and not marker.startswith("//"):
            return line
        if (DIRECTIVE.match(body.lstrip()) or body.lstrip().startswith("|")
                or re.search(r"coding[:=]", body) or not is_decoration(body)):
            return line
        label = label_of(body)
        return f"{indent}{marker} {label}\n" if label else None
    match = re.match(r"^(\s*)/\*(.*)\*/\s*$", raw)
    if match and family in (Family.SLASH, Family.HTML):
        indent, body = match.groups()
        if is_decoration(body):
            label = label_of(body)
            return f"{indent}/* {label} */\n" if label else None
        return line
    match = re.match(r"^(\s*)<!--(.*)-->\s*$", raw)
    if match and family in (Family.SLASH, Family.HTML):
        indent, body = match.groups()
        if is_decoration(body):
            label = label_of(body)
            return f"{indent}<!-- {label} -->\n" if label else None
        return line
    return line


def rewrite_block(block: Sequence[str], family: Family) -> list[str] | None:
    """Drop separator-only lines and strip runs from labeled ones.

    Returns the new lines, or None when the block has no separator and must be
    left untouched. Lines without a separator stay byte-identical.
    """
    opener, closer = _block_delimiters(block)
    parsed = [ParsedLine.parse(raw, i, len(block), family) for i, raw in enumerate(block)]
    if not any(is_decoration(p.body) for p in parsed):
        return None
    out: list[str] = []
    drop_first = drop_last = False
    for p in parsed:
        if not is_decoration(p.body):
            out.append(p.raw)
            continue
        label = label_of(p.body)
        if not label:
            drop_first = drop_first or p.first
            drop_last = drop_last or p.last
            continue
        if p.first:
            out.append(f"{p.indent}{opener} {label}\n")
        elif p.star:
            out.append(f"{p.indent}* {label}\n")
        else:
            out.append(f"{p.indent}{label}\n")
    if not out:
        return []
    if drop_first:
        text = out[0].lstrip()
        if text.startswith("*"):
            text = text.lstrip("*").lstrip()
        out[0] = parsed[0].indent + f"{opener} {text}"
    if drop_last:
        out[-1] = out[-1].rstrip("\n") + f" {closer}\n"
    return out


def process(text: str, family: Family) -> tuple[str, list[Finding]]:
    """Return the rewritten text and the findings that changed it."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    findings: list[Finding] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.lstrip()
        block_open = family in (Family.SLASH, Family.HTML) and (
            (stripped.startswith("/*") and "*/" not in stripped)
            or (stripped.startswith("<!--") and "-->" not in stripped)
        )
        if block_open:
            closer = "*/" if stripped.startswith("/*") else "-->"
            j = i + 1
            while j < len(lines) and closer not in lines[j]:
                j += 1
            if j < len(lines) and lines[j].rstrip().endswith(closer):
                rewritten = rewrite_block(lines[i: j + 1], family)
                if rewritten is not None:
                    findings.append(Finding(
                        line=i + 1, kind="block", old=line.rstrip("\n"),
                        new=" ".join(x.strip() for x in rewritten),
                    ))
                    out.extend(rewritten)
                    i = j + 1
                    continue
        new_line = rewrite_line(line, family)
        if new_line != line:
            findings.append(Finding(
                line=i + 1, kind="line", old=line.rstrip("\n"),
                new=(new_line or "").rstrip("\n"),
            ))
        if new_line is not None:
            out.append(new_line)
        i += 1
    return "".join(out), findings


def _git_ls_files(root: str) -> list[str]:
    try:
        out = subprocess.run(
            ["git", "-C", root, "ls-files", "-z"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [os.path.join(root, p) for p in out.decode().split("\0") if p]


def iter_files(roots: Sequence[str], excludes: frozenset[str] | set[str],
               tracked_only: bool) -> Iterator[str]:
    seen: set[str] = set()
    for root in roots:
        if tracked_only:
            candidates: Iterator[str] = iter(_git_ls_files(root))
        else:
            candidates = _walk(root, excludes)
        for path in candidates:
            if path not in seen:
                seen.add(path)
                yield path


def _walk(root: str, excludes: frozenset[str] | set[str]) -> Iterator[str]:
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in excludes and not d.endswith(".wt")
        )
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", action="append", default=None,
                        help="directory to scan; repeatable (default: .)")
    parser.add_argument("--exclude", action="append", default=None,
                        help="directory name to skip; repeatable")
    parser.add_argument("--tracked-only", action="store_true",
                        help="scan only git-tracked files")
    parser.add_argument("--fix", action="store_true",
                        help="rewrite the files instead of only reporting")
    args = parser.parse_args(argv)
    roots = args.root or ["."]
    excludes = DEFAULT_EXCLUDES | set(args.exclude or [])
    total = 0
    files = 0
    for path in iter_files(roots, excludes, args.tracked_only):
        if any(part in excludes for part in path.split(os.sep)[:-1]):
            continue
        fam = family(path)
        if fam is None:
            continue
        try:
            if os.path.getsize(path) > MAX_FILE_BYTES:
                continue
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            continue
        new, findings = process(text, fam)
        if not findings or new == text:
            continue
        files += 1
        total += len(findings)
        for finding in findings:
            if args.fix:
                print(f"{path}:{finding.line}: {finding.kind} "
                      f"{finding.old.strip()!r} -> {finding.new.strip()!r}")
            else:
                print(f"{path}:{finding.line}: {finding.kind} {finding.old.strip()}")
        if args.fix:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new)
    print(f"\n{total} finding(s) in {files} file(s)"
          + (" fixed" if args.fix else " (run with --fix to rewrite)"))
    return 0 if args.fix or not total else 1


if __name__ == "__main__":
    sys.exit(main())
