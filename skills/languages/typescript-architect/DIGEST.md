# typescript-architect digest

TypeScript 7 language and toolchain rules. Framework rules live in the framework's skill (React components are react-architect).

## Always-on rules

- `strict` plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noImplicitOverride`, `noFallthroughCasesInSwitch`; `verbatimModuleSyntax` for ESM.
- The compiler checks (`noEmit`), the bundler emits; `isolatedModules` in every app.
- Discriminated unions over optional fields; finish a switch with `assertNever`.
- `satisfies` for literals; `as` only after a validated parse.
- `unknown` at every boundary, narrowed by a parser or a guard.
- Type-only imports and exports; ESM named exports; a package's `exports` map, no deep imports.
- Type cost is instantiations: measure with `--generateTrace`, pin with `expectTypeOf`.
- No `enum`, `namespace`, `any`, or `!` without a proven check.

## Hard constraints

- Never a module that runs code on import.
- Never `skipLibCheck` without naming the broken dependency.

Invoke the full skill when: writing or reviewing TypeScript outside a framework, tuning `tsconfig`, or measuring type-check cost.

Full guide: invoke the typescript-architect skill.
