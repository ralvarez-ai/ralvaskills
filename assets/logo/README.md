# rsk logo assets

The rsk mark: three rows of a block "r" (a stem and two bars, the bottom bar shortened) with a dot at the baseline, reading as a gated terminal prompt beside the wordmark.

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

This folder holds the masters; `site/public/favicon.svg` is still the old placeholder until it is replaced with `assets/logo/favicon.svg`.
