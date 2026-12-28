---
name: nextjs-architect
version: 1.3.1
description: Next.js 16 standards - App Router only, server components by default with explicit `"use client"` boundaries, server actions for mutations, streaming Suspense, edge vs node runtime, Image/Font/Metadata APIs. Pairs with react-architect. Use when scaffolding or reviewing a Next.js app or auditing server/client boundaries.
---

# Next.js Architecture

Targets **Next.js 16** with **React 19**, **TypeScript strict**, **App Router only**. Builds on [react-architect](../react-architect/SKILL.md) for client-side patterns; this skill covers the Next-specific layers - server components, server actions, routing, data fetching, edge vs node, deployment. Concrete skeletons in [RECIPES.md](RECIPES.md); pinned dependencies in [STACK.md](STACK.md).

## 1. App Router only

The Pages Router is legacy. New code lives in `app/`; if you inherit a Pages Router app, **don't mix** unless mid-migration. Folder layout reference in [RECIPES § App Router folder layout](RECIPES.md#app-router-folder-layout).

Key conventions:

- **`page.tsx`** = the route's UI. **`layout.tsx`** wraps it. Both default to server components.
- **`loading.tsx`** wraps the route in Suspense automatically.
- **`error.tsx`** is a client component that wraps the route in an ErrorBoundary.
- **Route groups (`(name)`)** organize without adding URL segments.
- **`@slot`** is a parallel route - independent loading/error states, rendered into named slots in the parent layout.
- **Colocate, don't hoard.** Keep components next to the route that owns them and keep the route folder scannable; split into subfolders on a real responsibility seam, not a file count. See [code-design-refactor §4](../../refactoring/code-design-refactor/SKILL.md#4-extract).

## 2. Server components by default, client when needed

Every component is a **server component** unless you opt out with `"use client"`. The choice belongs to the leaf component that needs the client behavior - not the root.

### When to stay server

- Pure rendering - no state, no effects, no event handlers.
- Data fetching - `await db.query(...)`, `await fetch(...)`.
- Secrets / server-only logic - `process.env.STRIPE_SECRET_KEY` *only* loaded in server components.
- Markdown rendering, syntax highlighting, large dependencies you don't want shipped to the browser.

### When to flip to `"use client"`

- `useState`, `useEffect`, `useReducer`, any other hook.
- Browser-only APIs (`window`, `localStorage`, `IntersectionObserver`).
- Event handlers (`onClick`, `onChange`, etc.) - must be in a client boundary.
- Third-party libraries that use any of the above (most chart libraries, animation libraries).

### The boundary rule

- **Server passes data to client as props** - props must be JSON-serializable. Pass IDs, not class instances; pass plain objects, not Date (use ISO strings).
- **One `"use client"` directive** at the top of a file makes that *file* and everything imported into it run client-side. Hoist the directive to the smallest leaf.
- **Don't nest client → server.** Server components can be rendered inside client trees only as `children` props (slot pattern).

Skeleton: [RECIPES § Server / client boundary](RECIPES.md#server--client-boundary).

## 3. Data fetching

### Reads - direct from server components (hybrid default)

Per the project choice: **direct DB access from RSC for reads**, server actions for UI-driven writes (route handlers only for webhooks and external clients, see §7). Cleaner UX (single round-trip), type-safe end-to-end.

- **`getUser` lives in a server-only module** (`@/lib/users.server.ts` or marked with the `"server-only"` import). Prevents accidental bundling of DB code into the client.
- **Follow [sql-architect](../../databases/sql-architect/SKILL.md) SQL discipline** (parameterized queries, explicit column projections, migrations) through a Node/TS data layer (Drizzle, Prisma, `pg`, or `postgres.js` with `.sql` files); project DTOs before crossing into client components.
- **`notFound()`** triggers the closest `not-found.tsx` - proper 404 with the right HTTP status. Both **`redirect()` and `notFound()` throw internal control-flow errors** - never swallow them inside `try/catch` (call them outside `try/catch`, or call `unstable_rethrow(err)` in the `catch` block).

**When to flip to API routes for reads:** any of the following - and document the choice per project:

- You want a separate microservice topology (Next is the frontend BFF, backend is its own service).
- The same data is consumed by mobile clients or other web frontends; one HTTP API beats two implementations.
- Auth requirements force the boundary (e.g. backend has access controls direct DB calls can't replicate).

Skeleton: [RECIPES § Read directly from a server component](RECIPES.md#read-directly-from-a-server-component).

### Writes - server actions

Server actions are the canonical mutation pattern. No client-side fetch, no manual JSON handling.

- **`"use server"`** at the top of a file marks every export as a server action - accessible from client components via `import`.
- **Always re-authenticate inside the action.** Don't trust the calling context; verify the session.
- **Validate with Zod** at the boundary - same discipline as REST handlers per [rest-api-architect §7](../../protocols/rest-api-architect/SKILL.md#7-error-contracts---rfc-9457-problem-details).
- **`updateTag(tag)` in Server Actions** for immediate read-your-own-writes expiry (blocks the next render for fresh data); **`revalidateTag(tag, profile)`** (e.g. `revalidateTag("products", "max")`) for stale-while-revalidate background updates (Route Handlers/webhooks). Single-argument `revalidateTag(tag)` is deprecated in Next 16. Use `revalidatePath` when invalidating by route path.
- **Return discriminated unions** (`{ok: true, ...} | {ok: false, ...}`) so the client renders success vs. errors based on the field.

Skeleton: [RECIPES § Server action with Zod validation + form binding](RECIPES.md#server-action-with-zod-validation--form-binding).

### TanStack Query - when?

The [react-architect §5](../react-architect/SKILL.md#5-state-management---three-layers) recommendation stands inside client components - but in Next.js the trade-off shifts:

- **Server components fetch on the server.** TanStack Query's "server state cache" benefits don't apply when the page is server-rendered fresh.
- **TanStack Query earns its place in Next when:** there's substantial client-side data fetching (autocomplete, real-time updates, infinite scroll, polling), or you want optimistic UI for mutations beyond what server actions give.

## 4. Streaming with Suspense

Next App Router streams the HTML as RSC chunks resolve. Pair with `<Suspense>` for granular per-region loading.

- **`loading.tsx` is a route-level Suspense.** Per-region Suspense gives finer-grained streaming.
- **`error.tsx` is a route-level ErrorBoundary.** An inline `<ErrorBoundary>` (`react-error-boundary` or a custom one) for finer scoping.
- **Don't over-stream.** A page with 12 Suspense boundaries appears janky as chunks fill in. Target the genuinely slow regions.

Skeleton: [RECIPES § Per-region streaming with Suspense](RECIPES.md#per-region-streaming-with-suspense).

## 5. Edge vs Node runtime

Each route can declare its runtime via `export const runtime = "edge" | "nodejs"`. Defaults to `nodejs`.

- **Default `node`** - full Node API, npm packages with native modules, deepest compatibility.
- **`runtime = "edge"`** for low-latency, geographic-edge routes - auth verification, redirects, feature flags, A/B routing.
- **Edge restrictions:** no Node-only modules, no native bindings, smaller bundle limit. DB drivers vary - standard Postgres drivers don't work on edge.

Declaration + edge-compatible driver notes in [RECIPES § Edge runtime declaration](RECIPES.md#edge-runtime-declaration).

## 6. Metadata, Images, Fonts

### Metadata

- **Per-route `generateMetadata`** - async, runs on the server, has access to params.
- **Root `metadata` export** in `app/layout.tsx` for defaults (title template, OG defaults).
- **Don't hand-write `<head>`** - Next manages it for SEO + social embed correctness.

Example in [RECIPES § Metadata via `generateMetadata`](RECIPES.md#metadata-via-generatemetadata).

### `next/image`

- **Always `next/image`**, never `<img>` in App Router code. Handles responsive sizes, modern formats (AVIF/WebP), lazy loading, no layout shift.
- **Set `width` and `height`** (or `fill` with a sized parent). Prevents CLS.
- **`preload` only on above-the-fold images** (`priority` is deprecated in Next 16). Preloading everything defeats it.
- **Remote images need `remotePatterns`** in `next.config.ts` - strict allow-list for security.

### `next/font`

- **`next/font/google`** for Google Fonts; subsets + variable axes pinned at build time, no external request.
- **`next/font/local`** for self-hosted fonts.
- **Both eliminate FOIT/FOUT.** Don't use `@import` or `<link rel="stylesheet">` for fonts.

## 7. API routes - when

Server actions cover most mutations. API routes (`app/api/.../route.ts`) earn their place for:

- **Webhooks** - external services (Stripe, GitHub, etc.) POST to your API.
- **External clients** - mobile, public API, partner integrations.
- **Streaming responses** - server-sent events, NDJSON streams.
- **Non-React consumers** - anything that isn't a form submission from your own UI.

Inside API routes, follow [rest-api-architect](../../protocols/rest-api-architect/SKILL.md) - same conventions for status codes, errors (RFC 9457), versioning, idempotency.

## 8. Auth

- **Session-based for first-party apps** - `next-auth` (Auth.js v5) or a hand-rolled cookie session. `httpOnly`, `Secure`, `SameSite=Lax` cookies.
- **Enforce auth/authz in a Data Access Layer (DAL)** on every server read, Server Action, and Route Handler (for example `verifySession()` inside `"server-only"` modules). **Do not rely on `layout.tsx` alone** - layouts do not re-execute on sibling or child client navigations, so revoked sessions stay authorized across client transitions.
- **`proxy.ts`** at the project root (Next 16's name for `middleware.ts`, Node.js runtime) runs on matching requests for **optimistic redirects**, locale detection, and feature flags only - never as the sole authorization gate.
- **Server actions and API routes re-verify** the session and ownership because `proxy.ts` is not a substitute for per-handler authz.
- **External IdP** (Auth0, Cognito, Clerk) is the typical upgrade path; same [rest-api-architect §11](../../protocols/rest-api-architect/SKILL.md#11-authentication-patterns) trade-offs apply.

## 9. Caching

Next.js 16 shifts to explicit, opt-in caching with **`cacheComponents: true`** in `next.config.ts`. Full cache layers + override syntax in [RECIPES § Cache layers reference](RECIPES.md#cache-layers-reference).

Key rules:

- **Enable `cacheComponents: true` and mark cached functions/components with `"use cache"`**, setting lifetime via `cacheLife(...)` and tags via `cacheTag(...)` from `next/cache`. **`unstable_cache` is deprecated in Next.js 16.**
- **Don't cache user-specific data globally.** Read `cookies()` / `headers()` outside cached scopes (or pass user/tenant identifiers carefully without leaking across users).
- **`updateTag(tag)` vs `revalidateTag(tag, profile)`:** call `updateTag(tag)` inside Server Actions for immediate read-your-own-writes; call `revalidateTag(tag, "max")` for SWR background updates (Route Handlers/webhooks).
- **Most apps don't need cache surgery** - keep reads dynamic until profiling justifies caching.

## 10. Testing

Same approach as [react-architect §10](../react-architect/SKILL.md#10-testing) plus Next-specific:

- **Component tests** with Vitest + React Testing Library. Server components are rendered to strings by Next - testable in isolation as async functions returning JSX.
- **Server action tests** are unit tests of the action function. Call it with a `FormData` object, assert the return.
- **Playwright** for end-to-end against `next start` (built app) or `next dev` (in CI: build then start).
- **API route tests** invoke the route handler directly with a `Request` object; no HTTP server needed.

## 11. Deployment

- **Vercel** is the path of least resistance - first-class App Router, edge, streaming, ISR.
- **Self-host** via `next start` behind a reverse proxy, or `output: "standalone"` for a tiny Docker image (per [docker-architect](../../infra/docker-architect/SKILL.md)).
- **Static export** (`output: "export"`) when there's no dynamic server logic - drops half of Next's features but enables static hosting.
- **Always set the `NEXT_PUBLIC_*` env conventions** correctly - anything not prefixed is server-only.

## In an existing app

[react-architect's rules for existing code](../react-architect/SKILL.md#in-an-existing-app) apply, plus:

- **Check the installed major version** and read its docs; caching and request APIs differ between majors.
- **Pages to App Router goes route by route.** Both can run in one app; move leaf routes first, and expect a full page load when navigating between the two.
- **A major upgrade is its own change**, using the official codemods, before any feature work on top.
- **Moving a `"use client"` boundary down** is safe to do incrementally; verify what leaves the client bundle.

## 12. Cross-skill ties

- [react-architect](../react-architect/SKILL.md) - client patterns inside `"use client"` components.
- [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md) - Radix + Tailwind + a11y; design system tokens.
- [sql-architect](../../databases/sql-architect/SKILL.md) - direct DB access from RSC uses the same pattern (raw SQL + parameter binding).
- [security-reviewer](../../quality/security-reviewer/SKILL.md) - server actions and API routes are the new attack surface; same audit list applies.
- [observability-architect](../../infra/observability-architect/SKILL.md) - OpenTelemetry instrumentation via `@vercel/otel` or generic OTel SDK; trace_id propagated through RSC boundaries.
