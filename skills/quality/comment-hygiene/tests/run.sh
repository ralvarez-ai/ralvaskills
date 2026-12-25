#!/bin/bash
set -euo pipefail

ORIG_PWD="$(pwd)"
if [[ -n "${TS_PATH:-}" && "$TS_PATH" != /* ]]; then
  TS_PATH="$ORIG_PWD/$TS_PATH"
  export TS_PATH
fi

cd "$(dirname "$0")/.."

echo "python scanner"
python3 -m unittest discover -s tests -p 'test_*.py'

echo "ts scanner"
if node -e 'require.resolve(process.env.TS_PATH || "typescript")' >/dev/null 2>&1; then
  out=$(node scripts/audit_comments_ts.mjs --root tests/testdata/ts --format tsv 2>/dev/null)
  if grep -q 'https://example.com/not/a/comment' <<<"$out"; then
    echo "JSX text was read as a comment" >&2
    exit 1
  fi
  if grep -q 'biome-ignore' <<<"$out"; then
    echo "directive was reported" >&2
    exit 1
  fi
  tmp_ts=$(mktemp -d)
  trap 'rm -rf "$tmp_ts"' EXIT
  node -e '
    const fs = require("node:fs");
    const path = require("node:path");
    const dir = process.argv[1];
    const longBody = Array(450).fill("word").join(" ");
    fs.writeFileSync(path.join(dir, "sample.ts"), [
      "// " + "a".repeat(85),
      "// " + "b".repeat(85),
      "// " + "c".repeat(85),
      "export const a = 1;",
      "/** Summary",
      " * @param x " + longBody,
      " * @returns value",
      " */",
      "export function fn(x: string) { return x; }",
    ].join("\n") + "\n");
  ' "$tmp_ts"
  ts_reg=$(node scripts/audit_comments_ts.mjs --root "$tmp_ts" --baseline "$tmp_ts/missing.txt" \
    --line 100 --run 4 --block-lines 4 --block-chars 240 --severe-line 160 --severe-run 8 \
    --severe-block-lines 10 --severe-block-chars 800 --move-chars 2000 --move-lines 30 \
    --format tsv 2>/dev/null)
  if grep -q $'\trun\t' <<<"$ts_reg"; then
    echo "short 3-line run was flagged by block_chars" >&2
    exit 1
  fi
  if ! grep -q '^severe'$'\t''ts'$'\t''block' <<<"$ts_reg"; then
    echo "JSDoc contract was not capped at severe" >&2
    exit 1
  fi
  node scripts/audit_comments_ts.mjs --root "$tmp_ts" --write-baseline "$tmp_ts/base.txt" --baseline-min move >/dev/null 2>&1
  if grep -q $'\tblock\t' "$tmp_ts/base.txt"; then
    echo "--baseline-min move included severe block" >&2
    exit 1
  fi
  if node scripts/audit_comments_ts.mjs --root "$tmp_ts" --fail-on bogus >/dev/null 2>&1; then
    echo "invalid --fail-on did not exit non-zero" >&2
    exit 1
  fi
  echo "ts fixtures clean"
else
  echo "typescript not installed, skipping"
fi
