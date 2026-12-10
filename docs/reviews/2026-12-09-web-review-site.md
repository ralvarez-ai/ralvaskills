---
status: done
project: ralvaskills
date: 2026-12-09
related:
  - backlog/pending/58czsk-landing-build-fails-whenever-the-skill-count-changes.md
  - backlog/pending/jpg66y-landing-the-lock-table-overflows-at-320px-and-becomes-unread.md
  - backlog/pending/qzx85b-landing-no-robots-txt-or-sitemap.md
  - backlog/pending/14h36b-landing-building-needs-an-undocumented-variable.md
  - backlog/pending/n7g5fa-landing-no-content-security-policy.md
  - backlog/pending/22rb76-landing-the-type-has-no-scale.md
---
# Web site review, 2026-12-09

**Verdict:** the page renders and works, but it cannot be built from the current tree, and one table breaks at 320px.

**Reviewed:** a prerendered build from a copy (with the count constant patched in the copy), at 1440, 390 and 320px, light and dark, plus JavaScript off.

**Not checked:** performance, Firefox, Safari, screen reader, real phones, 400% zoom, the live host.

## Findings

| Severity | Area | Finding | Backlog |
|---|---|---|---|
| High | Build | data script asserts 68 skills, 70 exist (re-checked) | [58czsk](../backlog/pending/58czsk-landing-build-fails-whenever-the-skill-count-changes.md) |
| High | Layout | lock table overflows at 320px (re-checked) | [jpg66y](../backlog/pending/jpg66y-landing-the-lock-table-overflows-at-320px-and-becomes-unread.md) |
| Low | Discoverability | no robots.txt or sitemap | [qzx85b](../backlog/pending/qzx85b-landing-no-robots-txt-or-sitemap.md) |
| Low | Build | `VITE_REGISTRY_HOST` undocumented | [14h36b](../backlog/pending/14h36b-landing-building-needs-an-undocumented-variable.md) |
| Low | Security | no content security policy | [n7g5fa](../backlog/pending/n7g5fa-landing-no-content-security-policy.md) |

## Design system consistency

| Severity | Finding | Backlog |
|---|---|---|
| Low | 34 text sizes, `h3` in four styles | [22rb76](../backlog/pending/22rb76-landing-the-type-has-no-scale.md) |

Also seen: system fonts only, colour literals mostly in `src/styles/terminal.css`, no arbitrary Tailwind values.

## What works

The repository's verify gate passes, one `h1`, readable without JavaScript, visible focus on every stop, theme persists, the filter and copy controls announce their state. The counts on the page match the repository.

## UI proposals

None beyond the items above.

## Existing backlog items to check (not changed)

5swee6 (focus ring on teal) looked done.
