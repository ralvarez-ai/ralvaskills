# nextjs-architect (digest)

Next.js 16 standards: App Router only, server components by default, server actions for writes, streaming, edge vs node, Image/Font/Metadata APIs.

## Always-on rules
- App Router only; no Pages Router code unless mid-migration.
- Every component is a server component; put `"use client"` on the smallest leaf that needs hooks, browser APIs or handlers.
- Props crossing server to client must be JSON-serializable DTOs (IDs, plain objects, ISO strings); never pass raw DB rows.
- Reads: direct from server components through a server-only DAL module. Writes: server actions.
- Server actions: `"use server"`, accept `(prevState, formData)` for `useActionState`, validate with Zod v4, re-verify session, call `updateTag(tag)` (immediate) or `revalidateTag(tag, profile)` (SWR; 2-arg required) / `revalidatePath`, return discriminated union.
- `notFound()`/`redirect()` throw internally: keep them outside `try/catch` (or `unstable_rethrow`).
- Streaming: `loading.tsx` and `error.tsx` per route; per-region Suspense for slow regions only.
- Runtime defaults to node; use edge only where latency justifies it (auth checks, redirects, A/B).
- Enforce auth/authz in the DAL per read/action (layouts do not re-run on sibling/child navs); `proxy.ts` is for optimistic redirects and flags only. Auth cookies: `httpOnly`, `Secure`, `SameSite=Lax`.
- Caching (Next 16): `cacheComponents: true`, `"use cache"` + `cacheLife()`/`cacheTag()` (not deprecated `unstable_cache`); don't cache user-specific data globally.
- Metadata via `generateMetadata` and root `metadata`; never hand-write `<head>`.
- `preload` only on above-the-fold images; remote images need `remotePatterns`.
- Only `NEXT_PUBLIC_*` env vars reach the client; the rest are server-only.
- Tests: Vitest + RTL for components, action functions as units, Playwright against `next start`, or `next dev` in CI (build then start).

- In an existing app, local conventions win; upgrades and router migration are separate changes, route by route.

## Hard constraints
- Never `<img>` in App Router code; always `next/image` with width/height or `fill`.
- Never load fonts with `@import` or `<link rel="stylesheet">`; use `next/font`.
- Never trust the client: server actions and API routes re-verify the session.
- Keep DB code in server-only modules so it never bundles to the client.

Invoke the full skill when: scaffolding or reviewing a Next.js app, auditing server/client boundaries, choosing edge vs node, designing caching, auth or middleware, or picking a deployment target.

Full guide: invoke the nextjs-architect skill.
