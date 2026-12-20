---
status: done
project: ralvaskills
date: 2026-12-20
related: [backlog/pending/q681b2-mockup-estate-finish-the-gate-and-lifecycle-follow-up.md]
---

# Legacy mockup browser findings (2026-12-20)

The 2026-12-20 sweep ran `verify-mockup.mjs` over 18 active rounds in the six repos that have Playwright and axe installed. Every December round passed (302 checks total, 270 in the December rounds). The findings below are in older October/November rounds and are **accepted as they stand**: those rounds are frozen proposals or canvas exports, and no fix is planned. Re-run any round from a package that has `playwright-core` and `axe-core`:

```sh
PLAYWRIGHT_CHROMIUM_EXECUTABLE=~/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome \
  node mockups/_shared/v1/verify-mockup.mjs <round> --no-shots
```

| Repo | Round | Checks | axe | Console | Overflow |
|---|---|---|---|---|---|
| ralvagym | `mockups/proposals/2026-10-24` | 10 | 26 | 1 | 166 px |
| ralvafi | `mockups/claude-design/2026-10-23` | 2 | 2 | 1 | - |
| benchmarks | `mockups/ui-proposals/2026-10-16` | 2 | 0 | 1 | 68 px |
| ralvasend | `mockups/claude-design/2026-11-04` | 2 | 0 | 1 | - |
| ralvapass | `mockups/claude-design/2026-11-04` | 2 | 0 | 1 | - |

## Details

### ralvagym `proposals/2026-10-24`

Four hand-drawn dashboard directions (`a` to `d`), both viewports:

- `aria-allowed-attr`: 7 nodes in `a`, 30 in `b`, 60 in `d` (calendar day cells with `role="button"` or tab semantics).
- `button-name`: 1 node in `a`/`b`, 3 in `c`, 5 in `d` (theme toggle and header icon buttons).
- `color-contrast`: 2 nodes in `a`, 4 in `c`, 6 in `d` (future-day labels in the week strip).
- `svg-img-alt`: 1 node in `b`, 3 in `d`, 4 in `a` (charts with `role="img"` and no name).
- Console: one 404. Overflow: `index.html` at 390 px, 166 px.

### ralvafi `claude-design/2026-10-23`

`ADSheet.dc.html` (Claude Design export): `color-contrast` on 2 nodes at both viewports, plus one 404 from the export runtime.

### benchmarks `ui-proposals/2026-10-16`

`index.html`: one 404 and 68 px of horizontal overflow at 390 px.

### ralvasend and ralvapass `claude-design/2026-11-04`

`landing-page.html`: one 404 each at 1440 px, from the canvas export's runtime references. No axe violations.
