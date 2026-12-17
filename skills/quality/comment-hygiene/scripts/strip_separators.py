#!/usr/bin/env python3
"""Find and strip decorative separator runs from comments.

A separator comment is decoration, not content:

    # -- recording -------------------------------------------------
    // ===================== Investments =====================
    /* ---------- states ---------- */
    <!-- ==================== MOTOR ==================== -->

The label carries the meaning; the run carries none. This script keeps the
label and drops the run, and deletes a comment line that held nothing else.
It never touches a directive, a license header or a line with code on it.

Separator run: four or more of ``- = _ ~ * + #`` or three or more
box-drawing characters, adjacent to whitespace or a line edge. That guard is
what leaves ASCII art such as ``+----+`` alone.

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

SEP_CHARS = r"\-=_~*#\u2500-\u257f"
EDGE = re.compile(rf"^[\s{SEP_CHARS}]+|[\s{SEP_CHARS}]+$")
RUN = re.compile(rf"(^|\s)[{SEP_CHARS}]{{3,}}(?=$|\s)")
BOX = re.compile(r"(^|\s)[\u2500-\u257f]{3,}(?=$|\s)")

HASH = {".py", ".sh", ".bash", ".zsh", ".yaml", ".yml", ".toml", ".rb", ".tf",
        ".hcl", ".ex", ".exs", ".ini", ".conf", ".pl", ".r", ".gradle",
        ".groovy", ".dockerfile", ".env"}
SLASH = {".go", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".css", ".scss",
         ".less", ".rs", ".c", ".h", ".cc", ".cpp", ".hpp", ".java", ".kt",
         ".php", ".swift", ".cs", ".dart", ".proto", ".vue", ".svelte"}
DASH = {".sql", ".lua"}
HTML = {".html", ".xml"}

DIRECTIVE = re.compile(
    r"^(?:!|go:|nolint|noqa|type:|@ts-|@jsx|eslint|prettier|biome-ignore|istanbul|"
    r"region|endregion|fmt:|pragma|vite-ignore|webpack|@preserve|@license|"
    r"sourceMappingURL)",
)

DEFAULT_EXCLUDES = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "site-packages",
    "dist", "build", ".next", ".cache", "vendor", "third-party", "gen",
    "generated", "pb", "__pycache__", ".tox", "target", ".mypy_cache",
    ".pytest_cache", ".ruff_cache", ".turbo", "out", ".wt", "coverage",
}


def family(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in HASH:
        return "hash"
    if ext in SLASH:
        return "slash"
    if ext in DASH:
        return "dash"
    if ext in HTML:
        return "html"
    return None


def _drop_runs(s):
    s = RUN.sub(lambda m: m.group(1), s)
    return BOX.sub(lambda m: m.group(1), s)


def has_sep(body):
    return _drop_runs(body) != body


def is_decoration(body):
    """A run at the start, or a trailing run after a short label.

    A bare ``---`` inside a sentence ("after the closing --- of the YAML") is
    prose, not decoration, so a mid-sentence run never counts.
    """
    s = body.strip()
    if not s:
        return False
    if re.match(rf"[{SEP_CHARS}]{{3,}}(?=$|\s)", s) or re.match(r"[\u2500-\u257f]{3,}(?=$|\s)", s):
        return True
    if re.search(rf"(^|\s)[{SEP_CHARS}]{{3,}}$", s) or re.search(r"(^|\s)[\u2500-\u257f]{3,}$", s):
        return len(clean(s)) <= 40
    return False


def clean(body):
    s = EDGE.sub("", _drop_runs(body))
    return re.sub(r"\s{2,}", " ", s).strip()


def rewrite_line(line, fam):
    """Return the rewritten line, None to delete it, or the line unchanged."""
    raw = line.rstrip("\n")
    m = re.match(r"^(\s*)(//+|#+|--|;)(.*)$", raw)
    if m:
        indent, marker, body = m.groups()
        if fam == "hash" and not marker.startswith("#"):
            return line
        if fam == "dash" and marker != "--":
            return line
        if fam == "slash" and not marker.startswith("//"):
            return line
        if (DIRECTIVE.match(body.lstrip()) or body.lstrip().startswith("|")
                or re.search(r"coding[:=]", body) or not is_decoration(body)):
            return line
        label = clean(body)
        return f"{indent}{marker} {label}\n" if label else None
    m = re.match(r"^(\s*)/\*(.*)\*/\s*$", raw)
    if m and fam == "slash":
        indent, body = m.groups()
        if has_sep(body):
            label = clean(body)
            return f"{indent}/* {label} */\n" if label else None
        return line
    m = re.match(r"^(\s*)<!--(.*)-->\s*$", raw)
    if m and fam == "html":
        indent, body = m.groups()
        if has_sep(body):
            label = clean(body)
            return f"{indent}<!-- {label} -->\n" if label else None
        return line
    return line


def rewrite_block(block, fam):
    """Drop separator-only lines and strip runs from labeled ones.

    Returns the new lines, or None when the block has no separator and must
    be left untouched. Lines without a separator stay byte-identical.
    """
    opener, closer = ("/*", "*/") if fam == "slash" else ("<!--", "-->")
    parsed = []
    for idx, raw in enumerate(block):
        s = raw.rstrip("\n")
        indent = re.match(r"^(\s*)", s).group(1)
        first, last = idx == 0, idx == len(block) - 1
        body = s.strip()
        if first:
            body = body[len(opener):]
        if last and body.rstrip().endswith(closer):
            body = body.rstrip()[: -len(closer)]
        star = False
        if not first:
            m = re.match(r"\s*\*+\s?", body)
            if m and fam == "slash":
                star = True
                body = body[m.end():]
        parsed.append({"raw": raw, "indent": indent, "star": star,
                       "body": body, "first": first, "last": last})
    if not any(is_decoration(p["body"]) for p in parsed):
        return None
    out = []
    drop_first = drop_last = False
    for p in parsed:
        if is_decoration(p["body"]):
            label = clean(p["body"])
            if not label:
                drop_first = drop_first or p["first"]
                drop_last = drop_last or p["last"]
                continue
            if p["first"]:
                out.append(f"{p['indent']}{opener} {label}\n")
            elif p["star"]:
                out.append(f"{p['indent']}* {label}\n")
            else:
                out.append(f"{p['indent']}{label}\n")
        else:
            out.append(p["raw"])
    if not out:
        return []
    if drop_first:
        s = out[0].lstrip()
        if s.startswith("*"):
            s = s.lstrip("*").lstrip()
        out[0] = parsed[0]["indent"] + f"{opener} {s}"
    if drop_last:
        out[-1] = out[-1].rstrip("\n") + f" {closer}\n"
    return out


def process(text, fam):
    """Return (new_text, [(line_no, kind, old_line, new_line)])."""
    lines = text.splitlines(keepends=True)
    out = []
    changes = []
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.lstrip()
        block_open = (fam == "slash" and s.startswith("/*") and "*/" not in s) or (
            fam == "html" and s.startswith("<!--") and "-->" not in s
        )
        if block_open:
            closer = "*/" if fam == "slash" else "-->"
            j = i + 1
            while j < len(lines) and closer not in lines[j]:
                j += 1
            if j < len(lines) and lines[j].rstrip().endswith(closer):
                rewritten = rewrite_block(lines[i: j + 1], fam)
                if rewritten is not None:
                    changes.append((i + 1, "block", line.rstrip("\n"),
                                    " ".join(x.strip() for x in rewritten)))
                    out.extend(rewritten)
                    i = j + 1
                    continue
        new_line = rewrite_line(line, fam)
        if new_line != line:
            changes.append((i + 1, "line", line.rstrip("\n"),
                            (new_line or "").rstrip("\n")))
        if new_line is not None:
            out.append(new_line)
        i += 1
    return "".join(out), changes


def _git_ls_files(root):
    try:
        out = subprocess.run(
            ["git", "-C", root, "ls-files", "-z"],
            capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [os.path.join(root, p) for p in out.decode().split("\0") if p]


def iter_files(roots, excludes, tracked_only):
    seen = set()
    for root in roots:
        if tracked_only:
            for path in _git_ls_files(root):
                if path not in seen:
                    seen.add(path)
                    yield path
            continue
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = sorted(
                d for d in dirnames if d not in excludes and not d.endswith(".wt")
            )
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                if path not in seen:
                    seen.add(path)
                    yield path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", action="append", default=None,
                    help="directory to scan; repeatable (default: .)")
    ap.add_argument("--exclude", action="append", default=None,
                    help="directory name to skip; repeatable")
    ap.add_argument("--tracked-only", action="store_true",
                    help="scan only git-tracked files")
    ap.add_argument("--fix", action="store_true",
                    help="rewrite the files instead of only reporting")
    args = ap.parse_args(argv)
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
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            continue
        new, changes = process(text, fam)
        if not changes or new == text:
            continue
        files += 1
        total += len(changes)
        for line_no, kind, old, new_line in changes:
            if args.fix:
                print(f"{path}:{line_no}: {kind} {old.strip()!r} -> {new_line.strip()!r}")
            else:
                print(f"{path}:{line_no}: {kind} {old.strip()}")
        if args.fix:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new)
    print(f"\n{total} finding(s) in {files} file(s)"
          + (" fixed" if args.fix else " (run with --fix to rewrite)"))
    return 0 if args.fix or not total else 1


if __name__ == "__main__":
    sys.exit(main())
