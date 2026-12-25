#!/bin/bash
set -euo pipefail

# Check every skill's DIGEST.md, the short always-on summary rsk loads when a
# skill is pinned. It must exist, stay under 40 non-blank lines and 3200 bytes
# (~800 tokens), carry no frontmatter and end by pointing at the full guide.
#
# Usage: check-digests.sh [skills-root]

root=${1:-skills}
max_lines=40
max_bytes=3200
exit_code=0

while IFS= read -r skill_md; do
  dir=$(dirname "$skill_md")
  name=$(basename "$dir")
  digest="$dir/DIGEST.md"

  if [ ! -f "$digest" ]; then
    echo "Missing DIGEST.md: $dir"
    exit_code=1
    continue
  fi

  lines=$(grep -cve '^[[:space:]]*$' "$digest" || true)
  if [ "$lines" -gt "$max_lines" ]; then
    echo "DIGEST.md has $lines non-blank lines (max $max_lines): $digest"
    exit_code=1
  fi

  bytes=$(wc -c < "$digest" | tr -d '[:space:]')
  if [ "$bytes" -gt "$max_bytes" ]; then
    echo "DIGEST.md is $bytes bytes (max $max_bytes, ~800 tokens): $digest"
    exit_code=1
  fi

  if [ "$(head -n 1 "$digest")" = "---" ]; then
    echo "DIGEST.md must not carry frontmatter: $digest"
    exit_code=1
  fi

  last=$(grep -ve '^[[:space:]]*$' "$digest" | tail -n 1 || true)
  if [ "$last" != "Full guide: invoke the $name skill." ]; then
    echo "DIGEST.md must end with 'Full guide: invoke the $name skill.': $digest"
    exit_code=1
  fi
done < <(find "$root" -name SKILL.md -not -path '*/.wt/*' 2>/dev/null | sort)

if [ $exit_code -eq 0 ]; then
  echo "Every skill has a valid DIGEST.md"
else
  echo ""
  echo "Fix: keep the digest short (max $max_lines non-blank lines, $max_bytes bytes), without frontmatter, ending with the pointer to the full guide."
fi

exit $exit_code
