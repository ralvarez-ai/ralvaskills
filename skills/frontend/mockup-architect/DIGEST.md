# mockup-architect (digest)

Self-contained HTML UI mockups: dated folders, gallery index, token variables, a fixed preview bar, versioned shared assets, lifecycle and verification.

## Always-on rules
- One `.html` opens from `file://`: inline or sibling CSS/JS, no build step, no CDN; never imports app code.
- Shared versioned library lives at `mockups/_shared/vN/` (tokens, stock chrome, fonts, pv-bar, verification helper). Rounds link one pinned version; copy assets only for frozen/standalone exports. Old rounds stay pinned; breaking changes create `vN+1`.
- Layout `mockups/<collection>/<YYYY-MM-DD>/` with an `index.html` gallery, a short round `README.md` (status, question, related doc, variants, verification, supersedes) and a one-line row in the root README. Root README stays a short index.
- Round folders hold page HTML, round CSS and reference images only; no duplicated stock CSS/fonts.
- Lifecycle statuses: proposal, decided, shipped, superseded, dropped. Delete losing proposal stories/screens and update the tracking index in the same wave as promotion. Archive only rounds docs still link; prune unlinked rounds and unreferenced capture folders. Add capture dirs to `mockups/.gitignore`; compress large images; review at 50 MB.
- Colours, radii, fonts are CSS variables on `:root`; variants are `:root[data-<axis>=<value>]`. Reuse the app's token names (`--bg --card --text --muted --line --line-strong --accent --btn-bg --btn-fg --shadow`).
- For an existing web screen, snapshot it with `scripts/snapshot.py` (mock or demo data) and write only `proposal.css`. Native and desktop screens use simulator, emulator, device or window screenshots as baselines and map tokens to platform theme roles.
- Native mockups: platform component shapes and elevation (sheets 28, FAB 16, cards 12, chips 8, fields, full-pill buttons), platform touch targets and pressed/state layers, real device corners and platform type roles; sharp brand marks/charts/hairlines stay on the brand layer only.
- One question per page; a page offering options says what is decided and recommends one. Numbers are real or marked sample.
- Pages that offer options use pv-bar.css and pv-bar.js (shared or copied). Axes go in `pv-config` JSON before pv-bar.js. State: `<html data-*>`, `localStorage pv-*`, `?key=value` (query wins, not persisted). Add class `pv-clear` to the last section.
- Axes only for what the owner can choose (palette, corners, accent, logo mark, density, theme). Check contrast of every variant, not only the default.
- Retrofit only pages that compare options; one-file-per-option rounds, JS-driven switchers and canvas exports are left alone. If the page is generated, change the generator and regenerate, never only the output.
- Static verify: `python3 scripts/check_mockups.py <mockups-root> --round <round-dir>` for parse, relative links, gallery coverage, README presence, duplicate hashes, size report.
- Browser verify: full WCAG 2.2 AA axe per page x variant x theme (not only contrast/target size), 1440/390 screenshots per variant, no console/page errors, no horizontal overflow, `file://` load smoke; run axe via local static server. Captures go to ignored/temp output unless committed as a reference image.

## Hard constraints
- A mockup never imports the app's code; mockups never touch the app's source.
- Superseded rounds move to `archive/` only when docs still link them; do not edit completed rounds.
- Never click in a script; render an exact variant by `?query` URL.

Invoke the full skill when: drawing, comparing, retrofitting or cleaning up mockups, or when a mockup offers options to choose between.

Full guide: invoke the mockup-architect skill.
