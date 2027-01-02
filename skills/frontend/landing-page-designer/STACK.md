# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
| --- | --- | --- |
| `axe-core` | 4.14.x+ | WCAG 2.2 AA accessibility rule checks served over local HTTP |
| `@axe-core/playwright` | latest compatible with `axe-core` 4.14.x+ | Playwright runner integration for `verify.js` / `verify-site` checks |
| Playwright / `playwright-core` | project-managed | Headless Chromium verification, JS-off checks, smoke tests and screenshots |

## Notes

- Serve proposal pages over a local HTTP server (never `file://`), because Chromium treats `file://` as an opaque origin and blocks stylesheet reads `axe-core` needs.
- Run `axe-core` with tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa`, `wcag22a`, `wcag22aa`, `best-practice` (`wcag21a` covers `label-content-name-mismatch`, WCAG 2.5.3).
- No motion library ships with this skill; see [motion-designer/STACK.md](../motion-designer/STACK.md) when adding one optional engine.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.7.0_
