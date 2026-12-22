---
status: done
project: ralvaskills
date: 2026-12-22
related: [designs/2026-05-20-technical-specification.md]
---

# Review: brand-identity-designer and social-post-designer

Audited the first versions of `skills/frontend/brand-identity-designer/` and
`skills/frontend/social-post-designer/` against the skill authoring specification, existing
frontend skills, the private generic `social-post-architect` draft, current Instagram and Meta
documentation, and the repo lint and registry gates.

## Findings

- **medium: stale platform limits in the source draft.** The private social draft listed 10
  carousel slides via the API and 100 API posts per rolling 24 hours. Meta's content publishing
  documentation checked 2026-12-22 lists up to 20 slides and 100 publishes per rolling 24 hours,
  with JPEG as the only image format. The new skill states the current values and tells the
  reader to verify them before a large change. Evidence:
  https://developers.facebook.com/documentation/instagram-platform/content-publishing
- **medium: story safe zones were only a single minimum.** The 250/340 px minimum stays, and the
  checks now add Instagram's link-sticker guidance of roughly 14% top (270 px) and 20% bottom
  (384 px) so a CTA is not hidden by the sticker. Evidence:
  https://help.instagram.com/192168966243613
- **low: logo rubric gate disagreed between body and reference.** The body gated distinctiveness,
  small-size legibility, rights and vector quality (lines 1, 2, 5, 7); the reference gated lines
  2, 5, 7, 8. Aligned the reference to lines 1, 2, 5, 7.
- **low: check_images.py carried an unused `--current` flag.** Removed before tests; the CLI now
  has only documented flags (`--format`, `--expect`, `--ratio`, `--json`, files).
- **low: social spec example used product copy from the drafting project.** Replaced with generic
  English placeholder copy so no private copy leaks into the public skill.
- **pass: naming, category and bundle.** Both use the `-designer` suffix (they produce a design
  artifact or spec for a human), live under `frontend/` with the other visual designers, are
  listed in the `design` bundle and the SPECS tree and roadmap, and carry no `STACK.md` because
  neither depends on pinned library versions (same rule as `mockup-architect` and
  `landing-page-designer`).
- **pass: overlap and boundaries.** `brand-identity-designer` is distinct from `ui-ux-architect`,
  `frontend-design`, `landing-page-designer` and `mockup-architect`; `social-post-designer` keeps
  motion in `remotion-architect` and records in `docs-architect`. All cross-links resolve and
  every template, reference and script path in the new files exists.
- **pass: authoring gates.** SKILL bodies are 133 and 177 lines (about 8.1 KB and 10.4 KB);
  DIGEST files are 19 non-blank lines each and end with the required pointer; no em or en dashes
  appear under the new skills; links checked (0 broken); descriptions parsed from frontmatter are
  491 and 540 bytes.
- **pass: scripts exercised.** `contrast.py` passed normal, large, shorthand hex, `rgb()` and
  `--json` cases and failed an equal-colour pair and a white-on-red normal-text pair as expected.
  `check_images.py` passed a 1080x1350 PNG and a 108x135 JPEG, failed a mismatched expected size,
  and passed a 4:5 ratio check.
- **pass: repo gates.** `task skills:check`, `task lint`, `task lint:digests`, `task
  registry:check` (both new skills ready to publish at 1.0.0) and the focused Go tests passed.

## Follow-ups

- After the skills are published, retire or redirect the private generic
  `social-post-architect` draft so the two copies cannot drift; keep brand specifics in the
  private brand skill.
- Run a trigger eval on realistic prompts (logo refresh, palette choice, feed template, carousel
  review, alt text) before the next major version; this review covers static gates and script
  behavior, not model routing accuracy.
- Re-check the Instagram and Meta limits when the next API version is adopted; the skill already
  tells the reader to verify before a large change.
- `internal/config/catalog.toml` now lists both skills in the `design` bundle; rebuild the CLI
  before testing `rsk install design` from a local binary.
