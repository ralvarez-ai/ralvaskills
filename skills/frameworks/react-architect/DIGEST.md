# react-architect (digest)

React 19 client standards: TypeScript strict, feature-based folders, hooks-first composition, TanStack Query for server state, zustand for cross-tree client state, Suspense and ErrorBoundary at every async boundary, Radix for a11y.

## Always-on rules
- `strict` tsconfig with `noUncheckedIndexedAccess` and `exactOptionalPropertyTypes`.
- Use `unknown` for untyped boundaries, then narrow; `as` only after a validated parse (Zod).
- Discriminated unions over enum plus cast.
- Feature folder owns its UI, hooks, types, schemas and API queries; `index.ts` is the public surface.
- Zod `schemas.ts` per feature; parse at the API boundary.
- Function components only; one component per file; `<Component>Props` colocated; named exports preferred.
- Loading, error and empty states are real components.
- Event handlers passed as props; `memo`, `useMemo`, `useCallback` only when profiling or identity justifies.
- `useEffect` synchronizes with non-React systems; it does not fetch.
- Server state in TanStack Query: hierarchical array keys, `staleTime` tuned per resource, `refetchOnWindowFocus: true` default; keep `loadError` distinct from local mutation error.
- Context for static-ish cross-tree state (auth, theme, locale) with a stable provider value; expose an explicit optional hook for widgets shared across shells that may lack the provider.
- zustand only when Context performance or a non-trivial reducer justifies it.
- Suspense and ErrorBoundary above every async boundary; one per logical region.
- Forms: controlled inputs, Zod on submit, block double submit while pending.
- Styling: Tailwind by default, CSS Modules for one-offs, design tokens, media-query breakpoints and domain enums centralized; guard against literal control heights/radii in CI.
- Code-split at route boundaries; virtualize lists over 100 rows.
- Motion: CSS/WAAPI first; Motion (`motion/react`) for React layout, exits, gestures, springs and scroll; `m` + `LazyMotion` (or `motion/mini` for tiny lazy islands) trims bundle; `MotionConfig reducedMotion="user"`; GSAP only for bespoke timelines/ScrollTrigger/SVG; one motion library per project.
- Tests: Vitest, RTL queries by role/label/text, Playwright e2e, axe in tests; `tsc --noEmit` is the health gate.
- Toolchain: Biome (not ESLint or Prettier), oxlint only for a type-aware gap, SWC or Oxc, Rspack or Rolldown, Lightning CSS, Tailwind 4; `tsc --noEmit` is the type gate (TypeScript 7 is the native compiler).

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
