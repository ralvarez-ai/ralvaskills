# Logo and identity checks

Detailed checks for [brand-identity-designer](SKILL.md). Use these after the first round of
proposals and before any identity decision is recorded.

## 1. Evidence audit

Record one row per existing asset or material:

| Field | What to record |
| --- | --- |
| Path | Source file or folder |
| Role | Lockup, short mark, icon, palette, type, template, photo |
| Format and size | SVG, PNG, PDF, raster dimensions |
| Defects | Typo, wrong colour, third-party mark, tiny text, missing variant |
| Status | Canonical, deprecated or forbidden |

Also record the contact-sheet path and the date it was made. Do not delete archive material
before the owner decides; mark it forbidden and list the replacement.

## 2. Token and system checklist

- Raw values and semantic roles are separate files or clearly separated blocks.
- Every palette defines background, surface, text, muted, line, accent, on-accent, highlight and
  button roles; not just a pile of brand swatches. When print or signage is in scope, check
  CMYK/spot-ink gamut before locking vivid sRGB accents and record print equivalents.
- Fonts have named roles (display, body, data), licensed weights, fallbacks and a loading rule.
- One shape motif is reused across logo plates, tags, cards and frames; radius and cut values are
  tokens, not one-off literals.
- Every documented foreground/background pair passes the contrast gate in section 5.
- Text over an image or gradient is avoided, or protected by a solid panel with tested contrast.

## 3. Logo role matrix

| Role | Use | Must show |
| --- | --- | --- |
| Vertical lockup | Post headers, covers, documents | Full name, plate, wordmark |
| Horizontal lockup | Headers, video lower thirds, email signature | Mark plus wordmark, readable at its minimum width |
| Short mark | Avatar, favicon, watermark, corner bug | One idea, no body text, reads at 32 px |
| One-colour mark | Stamps, receipts, embossing, single-ink print | Same silhouette without relying on colour |

Document a minimum width for each lockup and a clear-space unit for all roles. Draw the clear
space once on the usage page, not on every asset.

## 4. Small-size test protocol

1. Render the actual pixels: 16 px, 32 px, 110 px avatar, 160 px lockup minimum and 200 px
   thumbnail. Do not judge a zoomed screenshot.
2. Put every role on white, dark, the accent colour and one single-colour ground.
3. Mask the short mark with a circle to simulate the avatar crop.
4. Put the short mark over a real photo at the worst case (busy detail and mid-tone).
5. Reject candidates with unreadable counters, fused letters, hairlines under about 2 px at
   32 px, or a silhouette that becomes a blob in one colour.

## 5. Contrast and colour

WCAG 2.2 Level AA thresholds:

- Normal text: 4.5:1 (SC 1.4.3).
- Large text: 3:1, where large means at least 24 px, or at least 18.66 px bold (SC 1.4.3).
- Meaningful UI boundaries, icons and graphical objects needed to understand content: 3:1
  (SC 1.4.11).
- Logotype text is exempt from SC 1.4.3, but a logo still needs to be legible; test it on every
  documented ground.

Use the bundled checker for hex and `rgb()` pairs:

```sh
python3 scripts/contrast.py '#1d1f1c' '#ffffff'
python3 scripts/contrast.py --pair '#ffffff:#ff0000:large' --pair '#1d1f1c:#ffffff'
python3 scripts/contrast.py --pair '#ffffff:#ff0000' --json
```

The script exits 1 when any pair misses its threshold. Use `:large` for a large-text pair and
`:ui` for a 3:1 non-text boundary. Record the tested pairs in the usage page. Never rely on
colour alone to distinguish two states.

## 6. Vector master checklist

- SVG with a `viewBox`; one artboard per exported role.
- Wordmark text is converted to outlined paths, or the mark is pure geometry. A delivered master
  must not depend on an installed font.
- No embedded raster images, base64 blobs, linked external files or live text layers.
- No unused gradients, filters, masks, groups or auto-generated ids; clean paths and sensible
  names.
- Include a one-colour variant and, when needed, an inverted variant with explicit semantic
  hex fills (primary, dark-ground, 1-ink dark, 1-ink white). Reserve `currentColor` for inline
  UI icons only; standalone masters used in `<img>`, favicons, CSS `background-image` or print
  ignore parent `color`.
- Lint every SVG master with `python3 ../svg-designer/scripts/check_svg.py <path>` before
  approval to reject `<text>`, rasters, external references and active/XSS payloads.
- Export PNG sizes from the master at exact target pixels. Never upscale a raster export.
- **Favicons, PWA icons and `<head>` wiring:**
  - `apple-touch-icon` (180x180): opaque background (iOS fills transparent corners black).
  - Non-maskable home-screen and PWA icons: 12-16% optical padding so corner masks do not clip flush strokes.
  - Android maskable icons: opaque background with the mark inside the central 80% safe zone.
  - SVG favicons: add a separate 16-unit integer optical cut for crisp 16/32 px rendering (avoid fractional coordinates that blur on rasterization) and handle dark browser tabs via `@media (prefers-color-scheme: dark)` ink switching or a high-contrast rounded plate.
  - Android 13+ themed icons: ship `ic_launcher_monochrome.xml`.
  - `<head>` links: wire `/favicon.svg`, PNG/`.ico` fallback, `apple-touch-icon`, `manifest`, separate light/dark `theme-color` media queries, consistent `og.png`, and a CSP-safe external `/theme-init.js` rather than inline scripts or data-URI favicons.
- Keep the editable master in the canonical logo folder. Review copies belong in the dated
  proposal round.

## 7. Rights and retirement checklist

- No manufacturer or third-party logo beside the brand mark; write the model or product name as
  text unless a written licence says otherwise.
- No real person's likeness or quote without a release; no invented endorsement.
- Fonts: licence covers the weights, formats and distribution used in the exports.
- Photos: licence or owner permission covers the surface and period of use.
- Retired marks: list the paths, the reason and the replacement. Remove or quarantine them and
  state that exports come only from the canonical folder.
- Never keep a file with a typo, a retired colour or an outdated lockup available for reuse.

## 8. Review rubric

Score each direction 0 (fails), 1 (acceptable) or 2 (strong). A direction ships at 12/16 or more
with no 0 on lines 1, 2, 5 or 7.

| # | Line | 0 | 2 |
| --- | --- | --- | --- |
| 1 | Distinctiveness | Generic or imitates another brand | Comes from the subject and is recognisable |
| 2 | Small-size legibility | Blob or unreadable at 32 px | Short mark reads at 32 px and avatar |
| 3 | Clear space and scale | No rules; lockup breaks at minimum width | Clear space and minimum widths documented and shown |
| 4 | Ground and colour | Fails on dark, light or single colour | Works on every documented ground and in one colour |
| 5 | Rights safety | Third-party mark, likeness or unlicensed asset | Own or licensed assets only |
| 6 | System coherence | Mark, shapes and type belong to different ideas | Mark, tokens and shape motif read as one system |
| 7 | Vector quality | Raster master, embedded bitmap or broken paths | Clean SVG master, outlined or geometric, no dependencies |
| 8 | Handoff readiness | No rules, tokens or ADR trail | Tokens, exports, rules and ADR decision recorded |

## 9. Round review template

```markdown
## Direction <name>
Scores: 1:_ 2:_ 3:_ 4:_ 5:_ 6:_ 7:_ 8:_ = _/16
Top issue: ...
Evidence: <gallery page, real-size tests, contrast pairs>
Proposed change (max 3 per round): ...
Decision: kept | changed | dropped
Owner: ...
```

## 10. Handoff checklist

- [ ] Canonical logo folder contains the masters and exports listed in the usage page.
- [ ] Tokens updated with raw values and semantic roles; contrast pairs recorded.
- [ ] Brand skill or rules table updated with shapes, type and allowed palettes.
- [ ] Every template that renders the mark renders the approved role and minimum width.
- [ ] Retired files are quarantined or explicitly marked forbidden.
- [ ] ADR accepted with context, options, decision and consequences.
- [ ] Decision shown in a dated round README and linked from the ADR.

## Sources checked

- W3C, Web Content Accessibility Guidelines (WCAG) 2.2, SC 1.4.3 and SC 1.4.11:
  https://www.w3.org/TR/WCAG22/
- W3C WAI, Understanding SC 1.4.11 Non-text Contrast:
  https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
