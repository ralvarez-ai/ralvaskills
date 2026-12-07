#!/bin/bash
set -euo pipefail

# Check for hyphens in Go module paths and cmd/<name> directories.
# A hyphen is legal in both, which is why it slips in, but it splits a name
# that a reader has to import or type. Dashes inside a file (comments,
# strings, prose) are fine; this checks names only.
#
# The host and, for known forges, the owner are skipped: you do not get to
# rename github.com or an organization. Everything below them is yours.

EXIT_CODE=0

forges="github.com gitlab.com bitbucket.org codeberg.org"

while IFS= read -r mod; do
  dir=$(dirname "$mod")
  module=$(awk '/^module /{print $2; exit}' "$mod")
  [ -n "$module" ] || continue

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
  echo "No hyphens in module or command names"
else
  echo ""
  echo "Fix: use lowercase letters and digits (cmd/registrygen, not cmd/generate-registry)."
fi

exit $EXIT_CODE
