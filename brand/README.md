# rsk logo assets

The rsk mark is **Pinned Stack (Proposal C)**: it translates `rsk.mod` and `rsk.lock` directly into geometry. Three stacked horizontal bars represent versioned, deterministic skill packs (and echo the multi-row ASCII terminal wordmark), while the shortened bottom bar leaves room for the family accent dot pinned at the bottom-right. It was designed to sit in Position B (derived from the family geometry), so rsk owns its own silhouette while staying visibly connected to the sister products.

## Directions considered

| Proposal | Position | Aim | Trade-off |
|---|---|---|---|
| A — Family Plate & Stepped Wordmark | A · Keep family mark | Leave the canonical family square+dot untouched and shift rsk's identity into a 6-row stepped-block lowercase wordmark mirroring the ASCII banner | As a bare 16px favicon or avatar, rsk could not be told apart from its sister apps |
| B — Approval Gate | B · Derived from family | Split the family square into two facing brackets `[ • ]` around the accent dot to represent the human-in-the-loop boundary ("Your agent asks. You approve. rsk installs.") | Highest-scoring direction on the rubric, but focused on the approval pause rather than the skill stack |
| D — Diamond Keyway | B · Derived from family | Combine the square, the `◆` diamond glyph knocked out of the centre, and the accent dot locked inside, reading as an auditable mechanical lock-plate | Slightly tighter internal clearance around the centre dot at 16px |
| E — Prompt Lock | C · Free-standing | Pair a terminal chevron `>` with a solid vertical accent pillar `\|` to show a CLI proposal halted at the approval boundary | Strongest free-standing option for pure terminal dialect, but less overtly tied to the family square+dot |
| F — Vault Bolt | C · Free-standing | Use a chamfered industrial lock-nut housing a horizontal accent pin to signal locked-down, deterministic infrastructure | Most distant from the family's square+dot vocabulary |

| File | Role | Ground |
|---|---|---|
| `symbol.svg` | Short mark, full colour | Light (`#f6f1e7` / white) |
| `symbol-on-dark.svg` | Short mark, full colour | Dark (`#0d1514`) |
| `symbol-mono-ink.svg` | One-colour mark | Light (`#1a1d1c`) |
| `symbol-mono-paper.svg` | One-colour mark | Dark (`#ffffff`) |
| `lockup-horizontal-on-light.svg` | Symbol + `rsk` wordmark | Light |
| `lockup-horizontal-on-dark.svg` | Symbol + `rsk` wordmark | Dark |
| `favicon.svg` | Adaptive favicon, 32 px plate `rx=6` | Light/dark via `prefers-color-scheme` |

## Geometry

- Grid: 32×32, bars 4 px tall at `y=4, 14, 24`; full bars `x=4..28` (24 wide), bottom bar 14 wide; dot `cx=25 cy=26 r=3`.
- Symbol box: 24×24 at `(4,4)`; lockup wordmark starts at `x=42`; lockup viewBox `0 0 90 32`.
- Wordmark: IBM Plex Sans outlines, lowercase `rsk`, cap height 16 px, baseline `y=25`.

## Colours (Teal & Sand)

- Light: ink `#1a1d1c`, accent `#0b6e6a`, plate `#f6f1e7`
- Dark: ink `#e8f1ee`, accent `#4fd1c0`, plate `#0d1514`

This folder holds the masters; `site/public/favicon.svg` is a copy of `assets/logo/favicon.svg`.
