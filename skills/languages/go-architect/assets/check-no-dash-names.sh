#!/bin/bash
set -euo pipefail

# Check for hyphens in Go cmd/<name> directories and, optionally, in module
# paths. A hyphen is legal in both, which is why it slips in, but it splits a
# name that a reader has to import or type. Dashes inside a file (comments,
# strings, prose) are fine; this checks names only.
#
# Policy: cmd/<name> directories never carry a hyphen and are always checked.
# Module paths are checked only with --modules: hyphenated module paths that
# already exist are grandfathered (no rename just for the rule), while new
# modules must be hyphen-free, so run the flag over a new module or a new
# tree in CI.
#
# The host and, for known forges, the owner are skipped: you do not get to
# rename github.com or an organization. Everything below them is yours.

usage() {
  cat <<'EOF'
Usage: check-no-dash-names.sh [--modules]

Checks every cmd/<name> directory under the tree for hyphens (always).

  --modules  also check module paths for hyphens, below the forge host and
             owner. Existing hyphenated module paths are grandfathered; use
             this flag to audit new modules.
  -h, --help show this help and exit

Exit code: 0 clean, 1 a hyphen was found, 2 bad usage.
EOF
}

CHECK_MODULES=0
while [ $# -gt 0 ]; do
  case "$1" in
    --modules) CHECK_MODULES=1 ;;
    -h | --help) usage; exit 0 ;;
    *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
  esac
  shift
done

EXIT_CODE=0

forges="github.com gitlab.com bitbucket.org codeberg.org"

while IFS= read -r mod; do
  dir=$(dirname "$mod")
  module=$(awk '/^module /{print $2; exit}' "$mod")
  [ -n "$module" ] || continue

  if [ "$CHECK_MODULES" -eq 1 ]; then
    host=${module%%/*}
    rest=${module#"$host"}
    rest=${rest#/}
    for forge in $forges; do
      if [ "$host" = "$forge" ]; then
        rest=${rest#*/}
        break
      fi
    done

    case "$rest" in
      *-*)
        echo "Hyphen in module name: $module ($mod)"
        EXIT_CODE=1
        ;;
    esac
  fi

  cmd="$dir/cmd"
  [ -d "$cmd" ] || continue
  for entry in "$cmd"/*/; do
    [ -d "$entry" ] || continue
    name=$(basename "$entry")
    case "$name" in
      *-*)
        echo "Hyphen in command name: ${entry%/}"
        EXIT_CODE=1
        ;;
    esac
  done
done < <(find . -name go.mod \
  -not -path './.git/*' \
  -not -path '*/vendor/*' \
  -not -path '*/third-party/*' \
  -not -path '*/testdata/*' \
  -not -path '*/node_modules/*' \
  -not -path '*/themes/*' \
  -not -path '*/.wt/*' \
  2>/dev/null | sort)

if [ $EXIT_CODE -eq 0 ]; then
  if [ "$CHECK_MODULES" -eq 1 ]; then
    echo "No hyphens in module or command names"
  else
    echo "No hyphens in command names"
  fi
else
  echo ""
  echo "Fix: use lowercase letters and digits (cmd/registrygen, not cmd/generate-registry)."
fi

exit $EXIT_CODE