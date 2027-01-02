# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
| --- | --- | --- |
| `playwright-core` | project-managed | Headless Chromium runner for `verify-mockup.mjs` and `scripts/snapshot.py` |
| `axe-core` | 4.14.x+ (matching `landing-page-designer`) | Full WCAG 2.2 AA accessibility rule checks over local HTTP |

## Notes

- Static checks (`scripts/check_mockups.py`) use Python 3 stdlib only.
- `verify-mockup.mjs` requires `playwright-core` and `axe-core` in the consuming project plus a Chromium binary (`PLAYWRIGHT_CHROMIUM_EXECUTABLE` when not on the default path).
- Serve mockups over a local HTTP server for `axe-core` checks (`file://` blocks stylesheet reads).

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.9.0_
