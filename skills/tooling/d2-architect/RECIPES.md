# D2 Architect Recipes

## Minimal .d2

```d2
direction: right

classes: {
  primary: {
    style: {
      fill: "#1a7f37"
      font-color: "#ffffff"
      bold: true
    }
  }
}

api: API {
  class: primary
  handler: POST /orders
}
db: Postgres

api -> db: query
```

## Frames as swimlanes (compressed pilot shape)

```d2
direction: down

vars: {
  d2-config: {
    layout-engine: elk
  }
}

classes: {
  gate: {
    style: {
      fill: "#9a6700"
      font-color: "#ffffff"
      bold: true
    }
  }
}

you: You {
  direction: right
  edit: Edit SKILL.md, bump version
  push: git push origin main
}

ci: CI {
  direction: right
  gen: go run ./cmd/registrygen
  gate: count != 0 ? {
    class: gate
    shape: diamond
  }
}

you -> ci: paths changed
ci -> gate: diff vs registry/index.json
```

Root `direction: down` stacks the frames top to bottom; each frame's own
`direction: right` flows its nodes left to right. A frame set to `down` is a no-op
(that is already the default).

## Render task (Taskfile.yml shape)

```yaml
docs:diagrams:
  desc: "Render docs/diagrams sources to .svg: every .d2 via d2 (required), every .mmd via mmdc (optional)"
  preconditions:
    - sh: command -v d2
      msg: "d2 not found on PATH. Install it (GOBIN=~/.local/bin go install github.com/d2lang/d2@latest), then re-run."
  cmds:
    - |
      set -e
      d2_files=$(find docs/diagrams -name '*.d2' | sort)
      if [ -n "$d2_files" ]; then
        for f in $d2_files; do
          echo "d2: $f -> ${f%.d2}.svg"
          d2 "$f" "${f%.d2}.svg"
        done
      else
        echo "no .d2 files found under docs/diagrams/"
      fi
      if command -v mmdc >/dev/null 2>&1; then
        mmdc_cfg=$(mktemp)
        # wrappingWidth:100000 turns off text-mode word wrap (the HTML mode htmlLabels:false
        # replaces was white-space:nowrap); the default ~200px splits words and eats spaces
        printf '{"htmlLabels":false,"flowchart":{"wrappingWidth":100000}}' > "$mmdc_cfg"
        for f in $(find docs/diagrams -name '*.mmd' | sort); do
          echo "mmdc: $f -> ${f%.mmd}.svg"
          mmdc -i "$f" -o "${f%.mmd}.svg" -c "$mmdc_cfg"
          python3 scripts/bake-diagram-bg.py "${f%.mmd}.svg"
        done
        rm -f "$mmdc_cfg"
      else
        echo "mmdc not on PATH: skipping .mmd (GitHub renders .mmd file views natively)"
      fi
```

## Export and verification commands

```sh
# Render one diagram (SVG or PNG; PNG needs d2 0.12+)
d2 docs/diagrams/name.d2 docs/diagrams/name.svg
d2 docs/diagrams/name.d2 docs/diagrams/name.png

# Normalize formatting before committing
d2 fmt docs/diagrams/name.d2

# Aspect-ratio sanity check (restructure beyond ~4:1)
grep -o 'viewBox="[^"]*"' docs/diagrams/name.svg | head -1

# Local .mmd export only (GitHub renders .mmd file views without any of this)
pnpm add -g @mermaid-js/mermaid-cli
mmdc -i docs/diagrams/name.mmd -o docs/diagrams/name.svg
```

## Inline Mermaid fence (doc page diagram)

````markdown
```mermaid
flowchart LR
  inbox[backlog inbox] --> ideas[ideas]
  ideas --> plans[plans]
  plans --> designs[designs]
  designs --> adr[adr]
  adr --> backlog[backlog item]
  backlog --> done["done/ + status: done"]
  done --> archive[archive]
```
````
