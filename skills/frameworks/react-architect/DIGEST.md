# react-architect (digest)

React 19 client standards: TS strict, feature folders, hooks-first, TanStack Query, zustand, Suspense/ErrorBoundary, Radix a11y.

## Always-on rules
- `strict` tsconfig: `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noPropertyAccessFromIndexSignature`, `isolatedModules`, `erasableSyntaxOnly` (`noEmit: true` on apps only, not `tsc -b` libs).
- Use `unknown` for untyped boundaries, then narrow; `as` only after a validated parse (Zod).
- Discriminated unions over enum plus cast.
- Feature folder owns its UI, hooks, types, schemas and API queries; `index.ts` is the public surface.
- Zod `schemas.ts` per feature; parse at the API boundary.
- Function components only; one component per file; `<Component>Props` colocated; named exports preferred.
- Loading, error and empty states are real components.
- Pass callback props for reuse; skip preemptive `useCallback` (React Compiler handles most cases). Memoize only when profiling or identity justifies.
- `useEffect` synchronizes with non-React systems; it does not fetch.
- Server state in TanStack Query: hierarchical array keys, `staleTime` tuned per resource, `refetchOnWindowFocus: true` default; keep `loadError` distinct from local mutation error.
- Context for static-ish cross-tree state (auth, theme, locale) with a stable provider value; expose an explicit optional hook for widgets shared across shells that may lack the provider.
- zustand only when Context performance or a non-trivial reducer justifies it.
- Suspense and ErrorBoundary above every async boundary (one per logical region); pair `useSuspenseQuery` with `QueryErrorResetBoundary` (`onReset={reset}`) and wrap query-key updates in `startTransition`.
- Forms: controlled inputs, Zod on submit, block double submit while pending.
- Styling: Tailwind by default, CSS Modules for one-offs, design tokens, media-query breakpoints and domain enums centralized; guard against literal control heights/radii in CI.
- Code-split at route boundaries; virtualize lists over 100 rows.
- Motion: CSS/WAAPI first; Motion (`motion/react`) for layout, exits, gestures, springs, scroll; `m` + `LazyMotion` (or `motion/mini`) trims bundle; `MotionConfig reducedMotion="user"`; GSAP only for bespoke timelines; one motion lib.
- Tests: Vitest, RTL queries by role/label/text, Playwright e2e, axe in tests; `tsc --noEmit` is the health gate.
- Toolchain: Biome (no ESLint/Prettier), oxlint only for type-aware gaps, SWC/Oxc, Rspack/Rolldown, Lightning CSS, Tailwind 4; `tsc --noEmit` (TS 7 native compiler).

- In an existing app, local conventions win; migrations are separate changes.

## Hard constraints
- No `any`.
- No class components.
- Never store fetched server data in `useState` or zustand.
- Never fetch in `useEffect`.
- No CSS-in-JS with runtime cost (styled-components, emotion).
- No Jest in new code.

Invoke the full skill when: writing or reviewing React components, hooks, client-side state, forms, routing or client test setup.

Full guide: invoke the react-architect skill.
