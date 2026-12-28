---
name: mockup-architect
version: 1.8.0
description: Standards for UI mockups as self-contained HTML - dated folders, a gallery index, tokens as CSS variables, a fixed preview bar that flips palette, corners, accent and mark variants, versioned shared assets, lifecycle and verification, native/desktop screenshot baselines, and a lo-fi wireframe mode (boxes, breakpoints, states, no tokens) that comes before high fidelity. Ships pv-bar, a snapshot script that freezes a live screen so a proposal is a CSS diff, and a static checker for links, galleries, duplicates and size. Use when wireframing, drawing, comparing, retrofitting or cleaning up mockups or UI proposals. Landing-page content is landing-page-designer.
---

# Mockup architect

How to build mockups that can be compared, screenshotted and decided on. Companion to
[landing-page-designer](../landing-page-designer/SKILL.md) (what a landing page must say) and
[ui-ux-architect](../ui-ux-architect/SKILL.md) (what the shipped UI must satisfy).

## 1. Rules

- **Self-contained.** One `.html` opens from `file://`: inline or sibling CSS/JS, no build step, no CDN.
  A mockup never imports the app's code.
- **Shared assets inside the repo are allowed and preferred.** Versioned shared library at
  `mockups/_shared/vN/` holds tokens, stock mockup chrome, fonts, `pv-bar` and verification helpers.
  A round links one pinned version; "self-contained" means no build/CDN/app imports, not that every
  byte is copied per folder. Copy assets into the round only when the round is frozen/exported or needs
  a different version.
- **Dated folder** `mockups/<collection>/<YYYY-MM-DD>/`, an `index.html` gallery linking every page, a
  row in the collection README (file, what it decides) and a short round `README.md` with status,
  question, related doc, variants, verification and supersedes/superseded-by. The root
  `mockups/README.md` is a short index, not a per-round essay.
- **Tokens, not literals.** Colours, radii and fonts are CSS variables on `:root`; variants are
  `:root[data-<axis>=<value>]` blocks. Same names as the app (`--bg --card --text --muted --line --line-strong
  --accent --btn-bg --btn-fg --shadow`) so the bar and the port both work.
- **One question per page.** A page that offers options says what is being decided and recommends one.
- **Honest data.** Numbers are real or marked sample.
- **Draw, do not ship.** Mockups never touch the app's source.

## 1b. Layout, sharing and lifecycle

Suggested repo layout:

```text
mockups/
  README.md                 # collections, active round, one-line rows
  .gitignore                # ignore capture/cache output
  _shared/
    v1/
      tokens.css            # design tokens, themes, variants, base/reset, document header
      mockup.css            # stock frames, controls, phone sheets, notes, gallery, spec tables
      pv-bar.css / pv-bar.js
      fonts/                # shared self-hosted faces when needed
      verify-mockup.mjs     # browser verification recipe/script (optional, needs Playwright + axe)
      README.md             # what v1 guarantees and how a round uses it
  ui-proposals/
    2026-12-14/
      README.md             # status, question, verification, related doc
      index.html
      overview.html
      ledger.html
      components.html
      round.css             # round-specific classes only
```

- Put tokens, stock mockup chrome (document header, desk/phone frames, common controls), `pv-bar`, fonts
  and verification helpers once, under a version. Old rounds stay pinned to the version they were drawn
  with; a breaking change creates `vN+1` instead of editing `vN`. Do not retrofit old rounds just for
  cleanup; edit them only to fix broken links or when asked.
- A round folder holds page HTML, its `index.html` gallery, a `README.md`, round-specific CSS and only
  the reference images it needs.
- **Lifecycle statuses:** `proposal`, `decided`, `shipped`, `superseded`, `dropped`. Record the status and
  `supersedes`/`superseded_by` in the round README and the root index row.
- **Pruning:** superseded rounds that docs still link move to `archive/`; rounds nothing links are dropped
  (Git history keeps them). Delete unreferenced capture folders; add capture directories (`shots/`,
  `.cache/`, `_captures/`) to `mockups/.gitignore`. Compress kept screenshots (WebP preferred for large
  boards). Treat 50 MB of tracked mockups as a soft review threshold: prune, compress, or move historical
  rounds to a separate archive/repo when it is crossed.
- Never edit an old round's completed content to make a new round's shared library fit; pin versions
  instead.

## 2. The preview bar (use it whenever a page offers options)

`assets/pv-bar.css` + `assets/pv-bar.js`; `assets/example.html` is a working page. In a repo with a
shared library, link `../../_shared/vN/pv-bar.*`; for a standalone export, copy both files next to the
mockups (or inline them). Do not link across repos.

1. Declare axes in `<script type="application/json" id="pv-config">` in `<head>`, before `pv-bar.js`. Each axis has
   `key`, `label`, `values: [{v, label, sw?}]`; the first value is the default; `when: {key, is}` shows an axis only
   while another has that value (e.g. accent only on palette B). Optionally set top-level `id` to namespace saved choices.
2. Style variants with `:root[data-<key>=<v>]`. The bar itself reads the page's tokens, so it needs no variants.
3. State is written to `<html data-<key>>`, persisted in `localStorage` as `pv:<id|pathname>:<key>` so separate mockups
   on the same origin do not overwrite each other's defaults, and forced by the query string (`?palette=b&accent=ink`).
   The query wins and is not persisted. A screenshot or parity script renders an exact variant by URL; never click in a script.
4. Add class `pv-clear` to the last section so the bar never covers content. Hide the bar in captures with
   `.pv{display:none}` (the bar root class rendered by `pv-bar.js`).
5. Accessibility: it is a `role=region` with `aria-pressed` buttons, 36px targets and a forced-colors rule. Check the
   contrast of every variant, not only the default; a variant that fails is a finding, not a footnote.

Axes worth offering: palette, corners (`soft`/`sharp`), accent, logo mark, density, theme (`light`/`dark`).
Keep each axis to what the owner can actually choose; a bar with ten axes decides nothing.

## Which method

| Case | Method |
|---|---|
| New component in a shared library | a story in the library's workbench (Storybook for web kits, debug `:catalog` + `@Preview` + Roborazzi for Compose kits) |
| Changing an existing web screen, shell, or style layer in an app with Storybook | a story in the app's Storybook (real tokens + components + live toolbar switchers for theme, style, palette, density and viewport) |
| Changing an existing web screen in an app without Storybook | snapshot plus `proposal.css` (below) |
| Existing native screen with Compose code | `@Preview` multipreviews + debug `:catalog` + Roborazzi baselines (`android-architect` §8) |
| Pre-code native or desktop exploration (no screen exists yet) | capture simulator/emulator/window baseline if present, then draw only the proposed delta beside it |
| New greenfield screen, brand, or landing pitch (no React/Compose shell yet) | HTML on the app's own tokens, reusing the shared mockup library |
| New screen whose structure is not settled yet | lo-fi wireframe first (below), then high fidelity on the app's tokens |

**Anti-clutter / sunset rule:** once a web app adopts Storybook (or an Android app adopts `:catalog` + Roborazzi), new UI proposals go there rather than into `mockups/`. Keep permanent stories/catalog screens only for shipped components and required states; **delete losing proposal stories/screens and update the tracking index in the same wave as promotion** (Git keeps history). Mark shipped HTML rounds as `shipped`/`superseded` in `mockups/README.md` and prune unreferenced captures. Do not add a mockup framework or a build step for throwaway brand/landing pitches. For native and desktop, map CSS tokens to the platform theme roles and keep device frames at real platform sizes; see [PLATFORMS.md](../ui-ux-architect/PLATFORMS.md). `snapshot.py` needs a URL, so native screens use screenshots (`adb exec-out screencap -p` for Android, `xcrun simctl io booted screenshot` for iOS, OS window capture for desktop) tiled into a contact sheet with an image tool (for example Pillow or ImageMagick `montage`) instead of HTML diffs; `app-reviewer`'s `capture.py` only navigates TOML web URLs via Playwright and does not accept local PNG inputs.

## Lo-fi wireframes (structure before style)

When a screen's structure is not settled yet - what regions exist, what order they read in, how they reflow - draw a lo-fi wireframe before spending a round on tokens. It is the same self-contained `.html` in the same dated round folder, with the visual layer paused:

- **No app tokens, no palette.** Grayscale boxes and labels on a neutral background; a system font stack only. Colour, radii, type scale and the `pv-bar` variant axes come back in the high-fidelity round, not here.
- **Structure is the question.** One question per page as always, but the question is structural: hierarchy, region order, what collapses or moves at each breakpoint. A wireframe that needs colour to be judged is a high-fidelity mockup wearing a disguise.
- **Show the size classes, not devices.** Draw each targeted size class (phone / tablet / desktop) side by side or toggled, never device or orientation names ([LAYOUT §6](../ui-ux-architect/LAYOUT.md#6-responsive)). Mark where columns stack, panels become sheets, toolbars collapse.
- **Show the states that touch data.** Empty, loading, error and success, not just the happy path ([ui-ux-architect §5](../ui-ux-architect/SKILL.md#5-the-four-required-states---loading-error-empty-success)). A first-time empty and a filtered empty are different boxes.
- **Real or marked-sample content.** Placeholder text is fine; real numbers are better. The wireframe decides placement and density, not copy.
- **Promote, do not fork.** When the structure is agreed, the high-fidelity round reuses the same folder and layers tokens on the agreed skeleton; the wireframe stays as the round's `proposal` history. Do not redraw the structure from scratch in the hi-fi pass.

## 2b. Native mockup checklist

Check a native screen or round before judging it:

- [ ] Sheet, dialog, FAB, card, chip, field, button and icon-button shapes follow the platform component defaults (Android Material 3 scale: sheet/dialog 28, FAB 16, card 12, chip 8, field 4 or the product's token, button full pill); no all-square interactive layer unless flattening is a written decision.
- [ ] Brand sharpness stays on the brand layer (mark, wordmark, chart plots, hairlines, editorial type); interactive surfaces take platform shapes.
- [ ] Touch targets are platform-sized (48 dp Android, 44 pt iOS), with pressed/ripple or state-layer feedback and no hover-only affordance.
- [ ] Device frames use real platform corner radii (20-32 dp phone corners), insets/safe areas and platform chrome; never fake OS dialogs, pickers, keyboards or notifications.
- [ ] Type roles map to the platform scale (for example Material 3 type scale roles), not desktop CSS sizes shrunk into a phone frame.
- [ ] Overlays use platform elevation/shadow levels with a scrim, and surface tone separates cards from canvas.

## Proposals for a screen that already exists

Do not redraw it by hand. Freeze the rendered page and write only the difference:

1. `python3 scripts/snapshot.py <url> mockups/<collection>/<date> --ready <selector>` writes `baseline.html` (scripts removed, styles and images inlined) and `proposal.css`.
2. Write each option in `proposal.css` as `:root[data-v="a"] ...`, token overrides first. Find selectors by searching `baseline.html`; do not read it whole.
3. Compare `baseline.html`, `?v=a`, `?v=b` on one contact sheet with [app-reviewer's capture script](../../quality/app-reviewer/scripts/capture.py).
4. A change of structure CSS cannot express is a small edit to a copy of the baseline; a new screen or flow is drawn by hand with the snapshot's tokens.

Whatever was on screen is in the file: snapshot mock or demo data only. For options the owner flips between, add the preview bar with a `v` axis.

## 3. Retrofit checklist (existing mockups)

1. Only pages that compare options get the bar; single-spec pages do not. Rounds with one file per option (palettes or directions generated as separate files), JS-driven switchers that set properties from a map, and canvas exports are left alone: converting them means reworking the generator, which is a separate job. If a page is generated, change the generator and regenerate, never only the output.
2. Move the page's variant colours into `data-` blocks; remove ad hoc toggles.
3. Add the config, the two assets and `pv-clear`; keep the page working with the bar removed.
4. Open it with each `?query` once; check no console errors.
5. Record the change in the collection README and the round README.

## 4. Verification bar

Static checks: run `python3 scripts/check_mockups.py <mockups-root> --round <round-dir>` (or without
`--round` for a whole-tree survey). It checks HTML parse errors, relative links, gallery coverage, page
README presence, duplicate asset hashes and a size report. Old rounds may have existing broken links;
run the strict check on the round you touched.

Browser checks:
- Full WCAG 2.2 AA axe rule set (not only contrast and target size) for every page x variant x theme.
- 1440px and 390px screenshots per variant; review them, not only the default happy path.
- No console errors, no page errors, no horizontal overflow.
- Works from `file://` (smoke load); run axe over a local static server because `file://` blocks
  cross-origin stylesheet reads that axe needs. `pv-bar` state must be forced by query string, never clicks.
- Capture output goes to an ignored/temp directory unless a reference image is deliberately committed.

A reusable browser verifier, `verify-mockup.mjs`, can live in `mockups/_shared/vN/` and read the
`pv-config` JSON to enumerate variants automatically. It requires `playwright-core` and `axe-core` in the
consuming project and a Chromium binary (`PLAYWRIGHT_CHROMIUM_EXECUTABLE` when not on the default path).
