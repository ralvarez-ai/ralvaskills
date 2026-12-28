# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| astro | 6.x latest (7.x when stable) | Framework |
| typescript | 7.0.2 | Static typing - strict mode mandatory via `astro/tsconfigs/strict` (check Astro/`@astrojs/check` peer deps if still targeting 5/6) |
| @astrojs/check | 0.9.x | `astro check` - editor + CLI type diagnostics |
| @astrojs/sitemap | 3.x latest | Sitemap generation; requires `site:` in config |
| @astrojs/rss | 4.x latest | RSS feed for content collections |
| @astrojs/mdx | 4.x latest | MDX support - only if content needs live components |
| @astrojs/node | 9.x latest | Node adapter - self-hosted on-demand deployment |
| @astrojs/image | - | **Not needed.** `astro:assets` is built in; the standalone package is deprecated |
| @biomejs/biome | 2.6.9 | Lint + format |
| vitest | 5.1.2 | Unit tests (verify Astro container plugin peers if constrained) |
| @playwright/test | 1.x latest | E2E against `astro preview`, not `astro dev` |

## Framework islands

Add **only if an island is unavoidable** - see [SKILL.md §1](SKILL.md#1-the-rendering-model---the-one-rule-that-governs-everything-else).

| Dependency | Version | Purpose |
|---|---|---|
| preact | 10.x latest | Lightest island runtime (~4 KB). Default choice over React for islands |
| @astrojs/preact | 4.x latest | Preact integration |

If the project already standardizes on React for islands, use
[react-architect](../react-architect/STACK.md) - otherwise prefer Preact.

## Notes

- **Zero JS by default is the invariant.** If the bundle is non-trivial on a
  static content page, an island was added that shouldn't have been.
- **Import Zod from `astro/zod`**, never bare `zod`. The bundled version is
  pinned to Astro's schema resolution; a mismatched instance breaks it.
- **Collections live in `src/content.config.ts`**, not the legacy
  `src/content/<name>/config.ts`. Migrate before adding new collections; don't
  run both for the same data.
- **`site:` in `astro.config.mjs` is effectively mandatory** - canonical URLs,
  sitemap, and RSS all depend on it.
- **TypeScript 7 baseline** aligns with [typescript-architect](../../languages/typescript-architect/STACK.md): extend `astro/tsconfigs/strict` with `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noPropertyAccessFromIndexSignature`, `isolatedModules`, and `erasableSyntaxOnly: true` (keep `noEmit: true` on standalone app configs, not referenced `tsc -b` library projects). Keep TS at 5/6 only if your Astro or `@astrojs/check` version declares a narrower peer range.
- **Stay on `output: 'static'` without an adapter unless a route genuinely needs a runtime.**
  For mostly-static hybrid sites in Astro 5/6, keep `output: 'static'`, add an adapter, and mark dynamic routes `export const prerender = false`.
  Actions, Sessions, and Server Islands all require an adapter. Adding one adds
  a process to keep alive, cold starts, and a home for secrets.
- **Run `astro check` before every commit.** It is the only thing catching
  frontmatter-adjacent type errors at the boundary.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.3.0_