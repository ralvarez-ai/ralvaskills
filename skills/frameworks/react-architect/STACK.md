# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| react | 19.2 | UI library |
| react-dom | 19.2 | DOM renderer |
| typescript | 7.0.2 | Static typing - **strict mode mandatory** (native compiler; check plugin/framework peer deps if still targeting 5/6) |
| @tanstack/react-query | 5.100 | Server state (queries, mutations, cache) |
| zustand | 5.0 | Client global state when justified |
| zod | 4.x latest | Runtime validation at API + form boundaries (use `3.25+` if a resolver/peer requires it) |
| react-hook-form | 7.x latest | Form state for non-trivial forms |
| motion | 15.0 | Motion for React (`motion/react`): layout, exits, gestures, springs, scroll. See [ui-ux-architect MOTION](../../frontend/ui-ux-architect/MOTION.md) |
| @vitejs/plugin-react | 6.0 | Vite bundler integration |
| vitest | 5.1.2 | Unit + component test runner |
| @testing-library/react | 16.3 | Component testing - query by role/label/text |
| @playwright/test | 1.60 | End-to-end browser tests |
| axe-core | 4.14.1 | Accessibility violations (a11y) - see [ui-ux-architect](../../frontend/ui-ux-architect/STACK.md) |
| @biomejs/biome | 2.6.9 | Lint + format (replaces ESLint + Prettier) |

## Notes

- **TypeScript is non-negotiable.** Strict flags: [RECIPES.md § `tsconfig.json` - strict baseline](RECIPES.md#tsconfigjson---strict-baseline).
- **`@tanstack/react-query` for server state** - never store fetched data in `useState` / `zustand`.
- **`zustand` only when Context + local state don't fit.**
- **`@biomejs/biome`** replaces both ESLint and Prettier in 2026 - one tool, one config. Per [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md).
- **Vitest** for component + unit; **Playwright** for browser e2e. No Jest in new code.
- **TypeScript 7 baseline** aligns with [typescript-architect](../../languages/typescript-architect/STACK.md). Where framework/Vite/plugin peers still declare TS 5 or 6 ranges, keep `typescript` compatible until upstream releases add 7 support.
- **Motion:** CSS/WAAPI first; Motion (`motion/react`) is the React default, GSAP only for timeline-heavy set pieces, anime.js only for vanilla/SVG. See [ui-ux-architect MOTION](../../frontend/ui-ux-architect/MOTION.md#9-motion-libraries).
- **For Next.js apps**, react + react-dom are pinned by Next; this STACK still applies for client-side patterns.

_Last reviewed: 2027-01-01_
_Skill version at last review: 1.9.1_
