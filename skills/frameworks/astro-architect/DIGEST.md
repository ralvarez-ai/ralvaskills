# Astro Architect (digest)

Astro 6/7+ standards: zero-JS default, content collections, scripts, routing, forms, deployment.

## Always-on rules
- Default to `.astro`; use framework islands only when event handlers on HTML won't do.
- Interactivity ladder, cheapest first: CSS `:checked`/`:target`/`:hover`; `<details>`/`<dialog>`; processed `<script>` in the `.astro` file; `client:visible`/`client:idle` island; `client:load` last resort.
- Processed `<script>` tags bundle/dedupe/hoist; component scripts render once per page.
- Collections in `src/content.config.ts` need a loader and schema.
- Import Zod from `astro/zod`. Import order: `astro:content`, `astro/loaders`, `astro/zod`.
- Dates: `z.coerce.date()`.
- `getCollection` is unsorted: sort explicitly. Filter in the query. Use `getEntry` for lookup by id.
- Routes are file-based; static routes beat dynamic ones.
- Theme flash guard: `is:inline` plain JS in `<head>`. Prefer native MPA `@view-transition { navigation: auto; }` (zero JS, reduced-motion gated) ahead of `<ClientRouter />`; with `<ClientRouter />`, re-apply theme in `astro:after-swap` and rebind listeners in `astro:page-load`.
- Canvas 2D/SVG stages: use `IntersectionObserver`-gated `<script>` tags (+ reduced-motion fallback) before islands.
- Server Islands: `server:defer` applies to `.astro` components only (wrap framework islands inside).
- Hybrid mode (Astro 6/7+): `output: 'static'` + adapter + `export const prerender = false` on dynamic routes (`server` + `prerender = true` only when mostly dynamic).
- Actions: `action={actions.<name>}`, throw `ActionError` on auth/domain errors, narrow field errors with `isInputError()`.
- TS 7 baseline (or 5/6 if Astro/`@astrojs/check` peers require): strict + `erasableSyntaxOnly` + `noUncheckedIndexedAccess` + `exactOptionalPropertyTypes`.
- Scoped `<style>` by default; theme switching via `[data-theme]` custom properties, no hydrated picker.
- Images: `<Image>` from `astro:assets` on imported files; set width/height; remote images need `image.domains` or `remotePatterns`.
- Fonts: self-host with `@font-face`.
- Tests: Vitest for units; Playwright against `astro preview`, not `astro dev`.
- Set `site:` in `astro.config.mjs` at scaffold time.
- Stay `static` unless a route needs a runtime; SSR adds a process, cold starts and secret storage.

- In an existing site, local conventions win; upgrades and migrations are separate changes.

## Hard constraints
- Never ship a framework component for an interaction a processed `<script>` can do.
- Never `@import` a font from a CDN in CSS; it blocks render.
- Never hydrate a theme picker.
- Re-verify auth inside every Action handler; the calling context is not trust.
- Actions, Server Islands and Sessions need an adapter. Don't use them on a static site.
- Session data is server-stored; the cookie carries only the id.

Invoke when: scaffolding or reviewing an Astro site, wiring content collections, adding forms or Actions, choosing an adapter or rendering mode, or auditing client JS leaks.

Full guide: invoke the astro-architect skill.
