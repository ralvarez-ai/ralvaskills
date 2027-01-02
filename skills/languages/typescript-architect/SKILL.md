---
name: typescript-architect
version: 1.2.0
description: TypeScript 7 language standards - strict compiler flags, erasableSyntaxOnly, discriminated unions and satisfies over casts, unknown at boundaries, type-only imports, ESM exports maps, type-level cost measured with --extendedDiagnostics and --generateTrace, tsc as the gate, Biome and Vitest. Use when writing, reviewing or scaffolding TypeScript outside a framework's own rules (React components are react-architect).
---

# TypeScript Architect

The language and its toolchain. Framework rules belong to their skill: [react-architect](../../frameworks/react-architect/SKILL.md) for components and state, [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) for looks, [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md) for the surrounding repo. Configuration and idiom snippets live in [RECIPES.md](RECIPES.md); pinned versions in [STACK.md](STACK.md).

## 1. Compiler configuration

- `strict` plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`, `erasableSyntaxOnly` (TS 5.8+, required so `enum`, runtime `namespace`, and class parameter properties fail at compile time instead of crashing Node 26 native type stripping). Each one catches a bug class the base mode misses; a repo that turns one off says why in a tsconfig comment.
- `verbatimModuleSyntax` for ESM output. Libraries and CLIs use `module: "nodenext"` with `moduleResolution: "nodenext"`; apps that a bundler emits use `moduleResolution: "bundler"` paired with `module: "preserve"` (preferred) or `module: "esnext"`.
- `isolatedModules`: every file must transpile alone (Vitest, SWC and Oxc compile one file at a time).
- The compiler checks, the bundler emits: set `noEmit: true` **only in leaf app configs**. Referenced `composite: true` packages in a `tsc -b` graph cannot set `noEmit: true` (`TS6310: Referenced project may not disable emit`) - use `composite: true`, `declaration: true`, and `emitDeclarationOnly: true` instead.
- `skipLibCheck` only when a named third-party `.d.ts` is broken, with the dependency in a comment. A blanket override hides real errors in your own declaration files.
- One `tsconfig.base.json` at the root (skeleton in [RECIPES.md](RECIPES.md#tsconfigbasejson)); each package extends it and sets its own `include`/`outDir`.

## 2. Types

- **Discriminated unions over optional fields.** A `kind` (or `status`) field makes impossible states unrepresentable; finish every switch with an `assertNever(value)` ([RECIPES.md](RECIPES.md#discriminated-union--assertnever)) so a new member fails the build.
- **`satisfies` for literal objects** when you want the literal type kept and the shape checked (`const ROUTES = {...} satisfies Record<string, Route>`). `as` only after a validated parse, never to silence an error.
- **`unknown` at every boundary** (JSON, `catch`, `localStorage`, an RPC response), narrowed by a parser (Zod, valibot - see [RECIPES.md](RECIPES.md#zod-boundary-parse)) or a type guard. `any` spreads silently; `unknown` forces the check.
- Prefer type aliases for unions and intersections, interfaces for object shapes that can be extended or declaration-merged.
- **Branded primitives for ids:** `type ItemID = string & { readonly __brand: unique symbol }`, minted by one constructor.
- No `enum` (a union of literals or a `const` object is erasable), no `namespace`, no class parameter properties (`constructor(public x: number)` - declare fields explicitly and assign in the constructor body so Node 26 native type stripping works), no non-null `!` except after a check the compiler cannot see, with a comment saying which.
- Readonly by default: `readonly T[]`, `Readonly<T>` on inputs, `as const` for tables.

## 3. Modules and runtime

- ESM only. Type-only imports and exports (`import type`, `export type`) so a type never becomes a runtime import.
- A package's surface is its `exports` map with `"types"` listed first ([RECIPES.md](RECIPES.md#package-exports-map-types-first)); never deep-import another package's `src/`. Prefer `#*` subpath imports (`package.json` `imports`) over fragile relative climbs or duplicated TS/bundler path aliases ([RECIPES.md](RECIPES.md#-subpath-imports)).
- Named exports for libraries; a default export only where a framework requires one.
- No module that runs code on import. Something that must run is a script under `scripts/`, not an import side effect.
- **Explicit resource management & cancellation:** use `using` / `await using` (`Symbol.dispose` / `Symbol.asyncDispose`) for deterministic cleanup, compose outbound deadlines with `AbortSignal.any([callerSignal, AbortSignal.timeout(ms)])`, and prefer `Promise.withResolvers<T>()` over hoisted `let resolve` closures ([RECIPES.md](RECIPES.md#explicit-resource-management-using--await-using)).

## 4. Type-level performance

- Cost is **type instantiations**, not seconds. Run `tsc --extendedDiagnostics` before and after to compare total `Instantiations` counts on stdout; use `tsc --generateTrace <dir>` to emit Chrome trace JSON (`trace.json`/`types.json`) and find which file or type is hot.
- Keep conditional and mapped types shallow; `interface extends` for object types (an interface is checked once, a union alias re-evaluated at each use).
- Pin the inferred type in a test before optimising: `expectTypeOf<T>().toEqualTypeOf<{...}>()` in `*.test-d.ts` run with `vitest --typecheck` (or `typecheck: { enabled: true }`). Without `--typecheck`, `expectTypeOf` is a runtime no-op and silently passes. It catches a quiet `{ a: string }` to `{ a?: string }`.
- A giant string-literal union for what is really a table is a cost: use a `const` object and `keyof typeof`.

## 5. Errors

- Result unions (`{ ok: true; value } | { ok: false; error }`) or `Error` subclasses with `cause`; never throw a string.
- `catch (error)` is `unknown`: narrow with `Error.isError(error)` (ES2025+/Node 26) before reading `.message`. `error instanceof Error` (and `instanceof Uint8Array`) returns `false` across realms such as Node `vm` contexts, iframes, or Vitest `vmThreads` (use `ArrayBuffer.isView(x)` for typed arrays/buffers across realms).
- Assertion functions (`asserts value is T`) only for invariants that cannot fail in production.

## 6. Tooling

- **Gate:** `tsc --noEmit` in CI and the editor. TypeScript 7 is the native compiler (the Go port, `tsgo`), so the gate is already fast; a slow check is a type-design problem, not a tool one.
- **Lint + format:** Biome (see [repo-tooling-architect](../../tooling/repo-tooling-architect/SKILL.md)); `oxlint` only for a type-aware rule Biome lacks.
- **Test:** Vitest, with type tests (`expectTypeOf` in `*.test-d.ts`, executed via `vitest --typecheck` or `typecheck: { enabled: true }`) beside the unit tests. Default to `pool: "threads"` or `pool: "forks"` for `jsdom` suites (or switch to `happy-dom`). `pool: "vmThreads"` creates a fresh Node `vm` context per file (it is **not** environment reuse - reuse is `isolate: false` on `threads`/`forks` with thorough global/DOM cleanup), leaks Node `vm` ESM module caches under `jsdom` (causing OOMs unless `vmMemoryLimit` is tuned or `vmForks` is used), and introduces cross-realm `instanceof Error` / `Uint8Array` hazards.
- Pin every tool in `mise.toml`; [STACK.md](STACK.md) lists the versions this skill was written against.
