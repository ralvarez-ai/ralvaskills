#!/usr/bin/env python3
"""Audit overlong comments in Go and Python source.

Warn defaults: line > 100 chars, run >= 4 lines, block >= 4 lines or > 240 chars,
docstring >= 4 lines or > 240 chars. Severe defaults: line > 160, run >= 8,
block or docstring >= 10 lines or > 800 chars.

TypeScript needs grammar-aware parsing, so it has its own script:
audit_comments_ts.mjs.

Exit codes: 0 clean, 1 findings with --fail-on, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import os
import re
import subprocess
import sys
import tokenize
from dataclasses import dataclass
from enum import StrEnum
from typing import NamedTuple

GO_EXT = ".go"
PY_EXT = ".py"

DEFAULT_EXCLUDES = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "site-packages",
    "dist", "build", ".next", ".cache", "vendor", "third-party", "gen",
    "generated", "pb", "__pycache__", ".tox", "target", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".turbo", "out", ".wt", "coverage",
}

GENERATED_GO = re.compile(r"(\.gen|\.pb|_gen)\.go$")
GENERATED_PY = re.compile(r"_pb2(_grpc)?\.py$|_pb2\.pyi$")

DIRECTIVE = re.compile(
    r"^(?:"
    r"go:(?:build|generate|embed)|"
    r"line\s|nolint|lint:|export\s|extern\s|sys\s|example\s|revive:|"
    r"golangci:|noinspection|"
    r"!\/|-\*-|coding[:=]|noqa|type:|pyright:|pylint:|fmt:|isort:|ruff:|"
    r"mypy:|pragma:|"
    r"@ts-|eslint-|prettier-|istanbul ignore|@format|@jsx|"
    r"#region|#endregion|"
    r"(?:code generated .* do not edit)|(?:this file (?:is|was) generated)"
    r")",
    re.IGNORECASE,
)

LICENSE = re.compile(
    r"copyright|licensed under|spdx-license-identifier|permission is hereby granted|"
    r"apache license|mozilla public license|gnu (?:lesser )?general public license|"
    r"all rights reserved|redistribution and use in source and binary forms",
    re.IGNORECASE,
)


class Level(StrEnum):
    """Finding severity, ordered by ``rank``."""

    WARN = "warn"
    SEVERE = "severe"
    MOVE = "move"

    @property
    def rank(self) -> int:
        return _RANK[self]


_RANK: dict[Level, int] = {Level.WARN: 1, Level.SEVERE: 2, Level.MOVE: 3}


class Finding(NamedTuple):
    """One overlong comment, as scanned."""

    level: Level
    lang: str
    kind: str
    start: int
    end: int
    chars: int
    path: str
    preview: str
    fingerprint: str


@dataclass(frozen=True)
class Cfg:
    """Thresholds, read once from the command line."""

    line: int
    run: int
    block_lines: int
    block_chars: int
    doc_lines: int
    doc_chars: int
    severe_line: int
    severe_run: int
    severe_block_lines: int
    severe_block_chars: int
    move_chars: int
    move_lines: int

    @classmethod
    def from_args(cls, args: argparse.Namespace) -> Cfg:
        return cls(**{name: getattr(args, name) for name in cls.__dataclass_fields__})


def verdict(kind: str, lines: int, chars: int, cfg: Cfg, movable: bool = True) -> Level | None:
    if movable and kind != "line" and (chars > cfg.move_chars or lines >= cfg.move_lines):
        return Level.MOVE
    if kind == "line":
        if chars > cfg.severe_line:
            return Level.SEVERE
        return Level.WARN if chars > cfg.line else None
    if kind == "run":
        if lines >= cfg.severe_run or (not movable and chars > cfg.move_chars):
            return Level.SEVERE
        return Level.WARN if lines >= cfg.run else None
    if kind == "block":
        if lines >= cfg.severe_block_lines or chars > cfg.severe_block_chars:
            return Level.SEVERE
        return Level.WARN if lines >= cfg.block_lines or chars > cfg.block_chars else None
    if kind == "docstring":
        if lines >= cfg.severe_block_lines or chars > cfg.severe_block_chars:
            return Level.SEVERE
        return Level.WARN if lines >= cfg.doc_lines or chars > cfg.doc_chars else None
    return None


def preview(text: str, limit: int = 120) -> str:
    return " ".join(text.split())[:limit]


def fingerprint(path: str, kind: str, body: str) -> str:
    """Stable id for a comment: path, kind and normalised text. Line numbers
    are left out on purpose, so a baseline survives edits above the comment."""
    norm = " ".join(body.split())
    return hashlib.sha256(f"{path}\t{kind}\t{norm}".encode()).hexdigest()[:16]


def load_baseline(path: str) -> set[str]:
    known = set()
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                known.add(line.split("\t", 1)[0])
    except FileNotFoundError:
        return known
    return known


def write_baseline(path: str, rows: list[Finding]) -> None:
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("# comment-hygiene baseline v1\n")
        fh.writelines(
            f"{r.fingerprint}\t{r.lang}\t{r.kind}\t{r.start}-{r.end}\t{r.chars}\t{r.path}\n"
            for r in sorted(rows, key=lambda r: (r.path, r.start))
        )


def _is_module_docstring(source: str, start: int) -> bool:
    prefix = source.splitlines()[: max(0, start - 1)]
    return all(not line.strip() or line.lstrip().startswith("#") for line in prefix)


def is_contract(kind: str, body: str, source: str, start: int) -> bool:
    """True when the block documents the API or a tool prints it, so moving it
    would take the contract away from the call site."""
    if kind == "docstring":
        if any(
            re.match(r"^\s*(args|arguments|returns|yields|raises|attributes)\s*:", line, re.IGNORECASE)
            for line in body.split("\n")
        ):
            return True
        return bool(_is_module_docstring(source, start) and "__doc__" in source)
    return bool(kind in ("run", "block") and re.match(r"^[\s*]*Package [A-Za-z_]", body))


def is_directive(text: str) -> bool:
    t = text.strip()
    return bool(DIRECTIVE.match(t) or DIRECTIVE.match(t.lstrip("/#*").strip()))


# Go

def scan_go(text: str):
    """Yield (kind, start_line, end_line, content) for Go comments."""
    n = len(text)
    i = 0
    line = 1
    comments = []  # (kind, start, end, own_line, body)
    line_has_code = False

    while i < n:
        ch = text[i]
        if ch == "\n":
            line += 1
            line_has_code = False
            i += 1
            continue
        if ch in " \t\r":
            i += 1
            continue
        if text.startswith("//", i):
            end = text.find("\n", i)
            end = n if end < 0 else end
            comments.append(("line", line, line, not line_has_code, text[i + 2:end]))
            i = end
            continue
        if text.startswith("/*", i):
            close = text.find("*/", i + 2)
            if close < 0:
                body, end = text[i + 2:], n
            else:
                body, end = text[i + 2:close], close + 2
            start_line = line
            line += text.count("\n", i, end)
            comments.append(("block", start_line, line, not line_has_code, body))
            line_has_code = True
            i = end
            continue
        if ch == '"':
            j = i + 1
            while j < n and text[j] not in '"\n':
                j += 2 if text[j] == "\\" else 1
            if j < n and text[j] == '"':
                j += 1
            i = j
            line_has_code = True
            continue
        if ch == "`":
            j = text.find("`", i + 1)
            j = n if j < 0 else j + 1
            line += text.count("\n", i, j)
            i = j
            line_has_code = True
            continue
        if ch == "'":
            j = i + 1
            while j < n and text[j] not in "'\n":
                j += 2 if text[j] == "\\" else 1
            if j < n and text[j] == "'":
                j += 1
            i = j
            line_has_code = True
            continue
        line_has_code = True
        i += 1

    run: list[tuple[int, int, str]] = []
    for kind, start, end, own_line, body in comments:
        if kind == "block":
            if body.strip() and not is_directive(body):
                yield ("block", start, end, body)
            continue
        if is_directive(body):
            if run:
                yield from _emit_run(run)
                run = []
            continue
        if own_line:
            if run and start == run[-1][1] + 1:
                run.append((start, end, body))
                continue
            if run:
                yield from _emit_run(run)
            run = [(start, end, body)]
        else:
            if run:
                yield from _emit_run(run)
            run = []
            if body.strip():
                yield ("line", start, end, body)
    if run:
        yield from _emit_run(run)


def _emit_run(run):
    if len(run) >= 2:
        first, last = run[0][0], run[-1][1]
        yield ("run", first, last, "\n".join(r[2] for r in run))
    else:
        start, end, body = run[0]
        yield ("line", start, end, body)


# Python

SIG_SKIP = {tokenize.NL, tokenize.ENCODING}


def scan_py(data: bytes):
    try:
        toks = list(tokenize.tokenize(io.BytesIO(data).readline))
    except (tokenize.TokenError, SyntaxError, UnicodeDecodeError):
        return
    src_lines = data.split(b"\n")
    run: list[tuple[int, str]] = []
    prev_sig = None

    def flush(end_line: int):
        nonlocal run
        if not run:
            return
        start = run[0][0]
        yield_kind = "run" if len(run) >= 2 else "line"
        text = "\n".join(t for _, t in run)
        if yield_kind == "run":
            yield ("run", start, run[-1][0], text)
        else:
            yield ("line", start, run[-1][0], text)
        run = []

    def close(end_line: int):
        nonlocal run
        out = list(flush(end_line))
        run = []
        return out

    for tok in toks:
        ttype, text, start, end, _ = tok
        line = start[0]
        if ttype == tokenize.COMMENT:
            own_line = not src_lines[line - 1][:start[1]].strip()
            body = text.lstrip("#").strip()
            if is_directive(body):
                for row in close(line - 1):
                    yield row
                continue
            if own_line:
                if run and line == run[-1][0] + 1:
                    run.append((line, body))
                else:
                    for row in close(line - 1):
                        yield row
                    run = [(line, body)]
            else:
                for row in close(line - 1):
                    yield row
                if body:
                    yield ("line", line, line, body)
            continue
        if ttype in SIG_SKIP:
            continue
        if run:
            for row in close(run[-1][0]):
                yield row
        if ttype == tokenize.STRING and (
            prev_sig is None or prev_sig.type in (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT)
        ):
            body = _strip_py_string(text)
            if body:
                yield ("docstring", line, end[0], body)
        prev_sig = tok
    for row in close(0):
        yield row


def _strip_py_string(text: str) -> str:
    i = 0
    while i < len(text) and text[i] in "rbuRBUfF":
        i += 1
    quote = text[i:i + 3] if text[i:i + 3] in ('"""', "'''") else text[i:i + 1]
    if not quote:
        return ""
    body = text[i + len(quote):]
    body = body.removesuffix(quote)
    return body.strip()


# helpers

def iter_files(roots, excludes, tracked_only: bool):
    seen = set()
    for root in roots:
        if tracked_only:
            for path in _git_ls_files(root):
                if not path or path in seen:
                    continue
                rel_parts = os.path.relpath(path, root).split(os.sep)[:-1]
                if any(part in excludes or part.endswith(".wt") for part in rel_parts):
                    continue
                seen.add(path)
                yield path
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(d for d in dirnames if d not in excludes and not d.endswith(".wt"))
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                if path not in seen:
                    seen.add(path)
                    yield path


def _git_ls_files(root):
    try:
        out = subprocess.run(
            ["git", "-C", root, "ls-files", "-z"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [os.path.join(root, p) for p in out.decode().split("\0") if p]


def scan_file(path: str, cfg: Cfg):
    ext = os.path.splitext(path)[1].lower()
    if ext == GO_EXT and GENERATED_GO.search(path):
        return []
    if ext == PY_EXT and GENERATED_PY.search(path):
        return []
    try:
        if os.path.getsize(path) > 2_000_000:
            return []
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return []
    text = data.decode("utf-8", "replace")
    if ext == GO_EXT:
        lang, rows = "go", scan_go(text)
    elif ext == PY_EXT:
        lang, rows = "py", scan_py(data)
    else:
        return []

    out = []
    for kind, start, end, body in rows:
        body = body.strip()
        if not body:
            continue
        lines = end - start + 1
        chars = len(body) if kind != "line" else len(body.strip())
        level = verdict(kind, lines, chars, cfg, movable=not is_contract(kind, body, text, start))
        if level is None:
            continue
        if LICENSE.search(body):
            continue
        out.append(Finding(
            level=level, lang=lang, kind=kind, start=start, end=end, chars=chars,
            path=path, preview=preview(body), fingerprint=fingerprint(path, kind, body),
        ))
    return out


def render(rows: list[Finding], fmt: str) -> str:
    if fmt == "tsv":
        header = "severity\tlang\tkind\tlines\tchars\tfile\tpreview\n"
        return header + "".join(
            f"{r.level}\t{r.lang}\t{r.kind}\t{r.start}-{r.end}\t{r.chars}\t{r.path}\t{r.preview}\n"
            for r in rows
        )
    if fmt == "md":
        out = ["| severity | lang | kind | lines | chars | location | preview |",
               "|---|---|---|---|---|---|---|"]
        for r in rows:
            out.append(
                f"| {r.level} | {r.lang} | {r.kind} | {r.start}-{r.end} | {r.chars} | "
                f"`{r.path}:{r.start}` | {r.preview.replace('|', '/')} |"
            )
        return "\n".join(out) + "\n"
    out = []
    for r in rows:
        out.append(
            f"{r.level:6} {r.lang:2} {r.kind:9} {r.start:>5}-{r.end:<5} {r.chars:>6}c  "
            f"{r.path}:{r.start}  {r.preview}"
        )
    return "\n".join(out) + ("\n" if out else "")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", action="append", default=None,
                    help="directory to scan; repeatable (default: .)")
    ap.add_argument("--exclude", action="append", default=None,
                    help="directory name to skip; repeatable")
    ap.add_argument("--tracked-only", action="store_true",
                    help="scan only git-tracked files")
    ap.add_argument("--dedupe", action="store_true",
                    help="skip files whose content was already scanned")
    ap.add_argument("--format", choices=("text", "md", "tsv"), default="text")
    ap.add_argument("--out", default=None, help="write the report here instead of stdout")
    ap.add_argument("--fail-on", choices=[level.value for level in Level], default=None,
                    help="exit 1 when a finding at or above this level exists")
    ap.add_argument("--baseline", default=None,
                    help="suppress findings whose fingerprint is listed in this file")
    ap.add_argument("--write-baseline", default=None,
                    help="write the current findings as a baseline and exit 0")
    ap.add_argument("--baseline-min", choices=[level.value for level in Level], default="warn",
                    help="lowest level recorded when writing a baseline")
    ap.add_argument("--line", type=int, default=100)
    ap.add_argument("--run", type=int, default=4)
    ap.add_argument("--block-lines", type=int, default=4)
    ap.add_argument("--block-chars", type=int, default=240)
    ap.add_argument("--doc-lines", type=int, default=4)
    ap.add_argument("--doc-chars", type=int, default=240)
    ap.add_argument("--severe-line", type=int, default=160)
    ap.add_argument("--severe-run", type=int, default=8)
    ap.add_argument("--severe-block-lines", type=int, default=10)
    ap.add_argument("--severe-block-chars", type=int, default=800)
    ap.add_argument("--move-chars", type=int, default=2000,
                    help="extract to docs/ above this size")
    ap.add_argument("--move-lines", type=int, default=30,
                    help="extract to docs/ at or above this many lines")
    args = ap.parse_args()

    cfg = Cfg.from_args(args)
    roots = args.root or ["."]
    excludes = DEFAULT_EXCLUDES | set(args.exclude or [])

    rows: list[Finding] = []
    hashes = set()
    for path in iter_files(roots, excludes, args.tracked_only):
        if os.path.splitext(path)[1].lower() not in (GO_EXT, PY_EXT):
            continue
        if os.path.basename(path).startswith("."):
            continue
        if args.dedupe:
            try:
                with open(path, "rb") as fh:
                    digest = hashlib.sha256(fh.read()).hexdigest()
            except OSError:
                continue
            if digest in hashes:
                continue
            hashes.add(digest)
        rows.extend(scan_file(path, cfg))

    if args.write_baseline:
        floor = Level(args.baseline_min)
        rows = [r for r in rows if r.level.rank >= floor.rank]
        write_baseline(args.write_baseline, rows)
        print(f"wrote {args.write_baseline} with {len(rows)} findings", file=sys.stderr)
        return 0

    suppressed = 0
    if args.baseline:
        known = load_baseline(args.baseline)
        before = len(rows)
        rows = [r for r in rows if r.fingerprint not in known]
        suppressed = before - len(rows)

    rows.sort(key=lambda r: (-r.level.rank, -r.chars, r.path, r.start))
    report = render(rows, args.format)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(report)
    else:
        sys.stdout.write(report)

    severe = sum(1 for r in rows if r.level is Level.SEVERE)
    moved = sum(1 for r in rows if r.level is Level.MOVE)
    note = f", {suppressed} baselined" if suppressed else ""
    print(f"\n{len(rows)} findings ({moved} move, {severe} severe) in "
          f"{len({r.path for r in rows})} files{note}", file=sys.stderr)
    if args.fail_on:
        floor = Level(args.fail_on)
        if any(r.level.rank >= floor.rank for r in rows):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
