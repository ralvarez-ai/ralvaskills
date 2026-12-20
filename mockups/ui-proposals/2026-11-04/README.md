# rsk landing directions and palettes (2026-11-04)

**Decides:** which landing-page direction and colour palette the rsk site should use.

- **status:** decided - direction 4 (combined) was the approved page; the palette set was reworked in `../2026-11-06/`
- **question:** which of the three directions (A, B, C, or the combined page) and which palette reads best for rsk?
- **related:** [`../2026-11-06/README.md`](../2026-11-06/README.md) (palette round 2, built from `direction-4-combined.html`)
- **variants:** four direction pages and six palette pages; each page is one option, so there is no preview bar
- **verification:** static check clean with this index and README; no browser run was recorded for the round
- **supersedes:** none
- **superseded by:** none (the palette comparison continues in 2026-11-06)

Open `index.html` for the gallery. The pages are standalone and open from `file://`.

| Page | Option |
|---|---|
| `direction-1.html` | A - "go.mod for your agent's skills" |
| `direction-2.html` | B - "58 skills for your coding agent" |
| `direction-3.html` | C - "your agent asks, you approve, rsk installs" |
| `direction-4-combined.html` | the combined page (approved) |
| `palette-current.html` | the current palette |
| `palette-ember.html` | Ember |
| `palette-ember-duo.html` | Ember + counterpoint |
| `palette-aurora.html` | Aurora |
| `palette-signal.html` | Signal |
| `palette-viewer.html` | the palette viewer |

The generators live in `_tools/`; `python3 -I _tools/build.py` rebuilds the pages.
