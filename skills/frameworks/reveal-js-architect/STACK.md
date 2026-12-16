# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| reveal.js | 6.0 | Core presentation framework |
| @revealjs/react | 0.2 | Official React wrapper (component-based slide authoring) |

## Notes

- Vanilla setup is the default target; `@revealjs/react` is an opt-in extension (SKILL.md §9), not a parallel default stack.
- React-side conventions (component structure, state) defer to [react-architect](../react-architect/SKILL.md) - this file only pins the reveal.js integration package.

_Last reviewed: 2026-07-16_
_Skill version at last review: 1.0.0_
