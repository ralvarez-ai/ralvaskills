# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| next | 16.2 | Framework (App Router only) |
| react | 19.2 | UI library (pinned by Next) - see [react-architect](../react-architect/STACK.md) |
| react-dom | 19.2 | DOM renderer |
| typescript | 7.0.2 | Static typing - strict mode mandatory (native compiler; check Next.js/plugin peer deps if still targeting 5/6) |
| zod | 4.x latest | Server action validation + boundary types (`z.flattenError`; `3.25+` if existing deps require) |
| @vercel/otel | latest | OpenTelemetry instrumentation when deploying on Vercel; generic OTel SDK otherwise - see [observability-architect](../../infra/observability-architect/STACK.md) |
| next-auth | 5.x (Auth.js) | Session-based auth for first-party apps |
| @biomejs/biome | 2.6.9 | Lint + format |
| vitest | 5.1.2 | Unit + component tests |
| @playwright/test | 1.60 | End-to-end tests against `next start` |

## Notes

- **Server actions are the canonical mutation mechanism.** API routes earn their place for webhooks, external clients, streaming.
- **Hybrid data access** (per the project's choice): direct DB from RSC for reads, server actions for UI-driven writes (route handlers for webhooks and external clients) - but `react-architect` and project conventions can override per project.
- **Runtime: node default; edge** only when latency justifies it (auth checks, redirects, A/B routing).
- **TypeScript 7 baseline** aligns with [typescript-architect](../../languages/typescript-architect/STACK.md) and [react-architect](../react-architect/STACK.md): strict flags plus `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes`, `noPropertyAccessFromIndexSignature`, `isolatedModules`, and `erasableSyntaxOnly: true` (keep `noEmit: true` on standalone app configs, not referenced `tsc -b` library projects). Keep TS compatible if your Next.js/plugin peer ranges still target 5/6.
- **Inherits the `react-architect` stack** for client-side patterns; this file pins only what's Next-specific.

_Last reviewed: 2026-12-25_
_Skill version at last review: 1.3.0_
