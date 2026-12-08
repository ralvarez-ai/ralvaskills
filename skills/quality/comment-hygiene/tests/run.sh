#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "python scanner"
python3 -m unittest discover -s tests -p 'test_*.py'

echo "ts scanner"
if node -e 'require.resolve("typescript")' >/dev/null 2>&1; then
  out=$(node scripts/audit_comments_ts.mjs --root tests/fixtures/ts --format tsv 2>/dev/null)
  if grep -q 'https://example.com/not/a/comment' <<<"$out"; then
    echo "JSX text was read as a comment" >&2
    exit 1
  fi
  if grep -q 'biome-ignore' <<<"$out"; then
    echo "directive was reported" >&2
    exit 1
  fi
  echo "ts fixtures clean"
else
  echo "typescript not installed, skipping"
fi
