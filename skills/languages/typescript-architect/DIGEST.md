# typescript-architect digest

TypeScript 7 language and toolchain rules. Framework rules live in the framework's skill (React components are react-architect).

## Always-on rules

- `strict` plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `noFallthroughCasesInSwitch`, `noPropertyAccessFromIndexSignature`, `erasableSyntaxOnly`; `verbatimModuleSyntax` for ESM (`moduleResolution: "bundler"` with `module: "preserve"`/`"esnext"`).
- Leaf apps set `noEmit: true` (bundler emits); referenced `composite: true` packages set `declaration: true` + `emitDeclarationOnly: true` (never `noEmit: true`, `TS6310`). `isolatedModules` in every app.
- Discriminated unions over optional fields; finish a switch with `assertNever`.
- `satisfies` for literals; `as` only after a validated parse.
- `unknown` at every boundary, narrowed by a parser or a guard; `Error.isError(error)` across realms (not `instanceof Error`).
- Type-only imports and exports; ESM named exports; a package's `exports` map, no deep imports.
- Type cost is instantiations: compare totals with `--extendedDiagnostics`, locate hot types with `--generateTrace`, pin with `expectTypeOf` in `*.test-d.ts` via `vitest --typecheck`.
- No `enum`, `namespace`, class parameter properties, `any`, or `!` without a proven check.
- Vitest + `jsdom`: prefer `pool: "threads"` or `"forks"` (`vmThreads` creates VM context per file, leaks under `jsdom`, breaks cross-realm `instanceof`; reuse requires `isolate: false` with cleanup).

## Hard constraints

- Never a module that runs code on import.
- Never `skipLibCheck` without naming the broken dependency.

Invoke the full skill when: writing or reviewing TypeScript outside a framework, tuning `tsconfig`, or measuring type-check cost.

Full guide: invoke the typescript-architect skill.
