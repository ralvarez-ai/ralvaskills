---
name: app-planner
version: 2.2.0
description: Plan a website, web app or native app before building it - requirements, top flows, screen map and URL map, target platform and form-factor matrix, layouts, static vs SSR vs SPA, framework choice, boundaries, data and state, auth, quality budgets, delivery order, agentic design loop. Use when starting a new site, web or native app, or adding a new set of screens to one. One feature is feature-planner; a portfolio concept is website-concept-designer.
---

# App Planner

Turns an idea into a one-document plan that fixes the user experience first and the architecture second. Framework rules live in [react](../../frameworks/react-architect/SKILL.md), [nextjs](../../frameworks/nextjs-architect/SKILL.md) and [astro](../../frameworks/astro-architect/SKILL.md); design rules in [ui-ux-architect](../ui-ux-architect/SKILL.md). Document skeleton in [RECIPES.md](RECIPES.md).

## 1. Interview first

Read the repository and docs, then ask only what they do not answer:

- Who uses it, how often, on what devices and networks?
- The 3 to 7 top tasks, and what happens if one fails?
- Public and indexable, or behind sign-in?
- How fresh must data be: build time, request time, live?
- Existing backend, brand, design system, hosting, team skills?
- Languages, offline needs, legal or accessibility obligations?

For a new area in an existing app, the existing choices stand unless a requirement breaks them.

## 2. Flows, screen map and URL map

Write the top flows with their unhappy branches ([FLOW §1](../ui-ux-architect/FLOW.md#1-write-the-flows-first)), derive the routes from them, and give every route an archetype ([LAYOUT §2](../ui-ux-architect/LAYOUT.md#2-page-archetypes)), a primary action and its URL state. A route no flow reaches is a question.

Then give every route its URL semantics: a slug convention stated once (lowercase, hyphenated, no dates unless the page is dated content), the canonical URL, an indexable vs `noindex` call with the reason (auth screens, search results and internal tools are `noindex`), and any redirect from an old or alternate URL. This URL map is the app's sitemap: it feeds the build's sitemap generation and is the checklist [seo-reviewer](../../quality/seo-reviewer/SKILL.md) audits the shipped `sitemap.xml` against. A web app with no public pages still writes the map and marks every route `noindex`.

## 3. Layout and visual direction

Decide the target matrix first: web phone/tablet/desktop, Android, iOS/iPadOS, macOS, Windows/Linux or a cross-platform framework ([PLATFORMS §1](../ui-ux-architect/PLATFORMS.md#1-decide-the-target-matrix-first)). Then decide the shell, navigation, size-class and narrow-screen behavior, insets and density, then the character, colour, type, shape and elevation roles and themes ([VISUAL](../ui-ux-architect/VISUAL.md)), and map shared tokens - colour, type, shape and elevation - to the platform roles ([PLATFORMS §4](../ui-ux-architect/PLATFORMS.md#4-shared-tokens-native-expression)). Draw the two or three hardest screens before any code: lo-fi wireframe first in [mockup-architect](../mockup-architect/SKILL.md) (structure, breakpoints, states), then high fidelity with real content. State where motion earns its place ([MOTION §2](../ui-ux-architect/MOTION.md#2-when-to-animate)).

Set the agentic design loop now: criteria to grade against, who generates and who evaluates, and what context the agent receives ([AGENTIC_DESIGN](../ui-ux-architect/AGENTIC_DESIGN.md)). A generator never approves its own screen.

## 4. Rendering model

Decide per route, starting from static and moving only when a requirement forces it.

| Choose | When |
|---|---|
| Static | content is the same for everyone and changes at publish time |
| Static with islands | mostly content, a few interactive pieces |
| Server rendered | per-request or per-user content that must appear fast or be indexed |
| Client rendered (SPA) | behind sign-in, long sessions, heavy interaction, no indexing |

## 5. Framework

Follow from §4, then team and existing stack: Astro or [Hugo](../../frameworks/hugo-architect/SKILL.md) for content sites; Next.js when server rendering or a server layer is needed with React; React with Vite for a SPA over an existing API; native apps with [android-architect](../../frameworks/android-architect/SKILL.md) (Jetpack Compose), SwiftUI, or a cross-platform option (Compose Multiplatform, React Native, Flutter) when native UX or device APIs matter; [wails](../../frameworks/wails-architect/SKILL.md) for a thin desktop shell (note Wails v3 mobile is experimental - keep a PWA or native wrapper fallback). Record why, and the strongest alternative rejected.

## 6. Boundaries and structure

- **Feature folders**, shared primitives in `components/ui/`, no feature importing another's internals.
- **One API client layer** that owns errors, auth headers and shape translation. Contracts per [rest-api-architect](../../protocols/rest-api-architect/SKILL.md).
- **Server decides, client presents**: validation and authorization are enforced on the server.
- **Wrap third-party libraries** that would be costly to replace.
- Extract a shared component or package on the second consumer, not before.

## 7. Data and state

Place each piece of state once: URL (what should survive reload and sharing), server cache, form, local component, then a global store only for what is left. For each screen note freshness (on load, polling, push), pagination, optimistic actions and what offline or failure looks like.

## 8. Auth and access

Web sessions use `HttpOnly`, `Secure`, `SameSite` cookies by default with CSRF and `Origin` checks for state-changing or cross-origin requests; tokens in `localStorage` need a written reason. Native apps use OIDC + PKCE via the system browser with tokens stored in the OS keychain (Android Keystore / Apple Keychain). Wails webviews drop `Set-Cookie` on custom schemes, so hold cookies in a Go jar or use OIDC with a loopback redirect ([wails-architect §4](../../frameworks/wails-architect/SKILL.md#4-session-cookies-the-custom-scheme-trap)). Name the roles and what each sees, define the expired-session and forbidden screens, and enforce access on the server for every request.

## 9. Quality budgets

Set them now, with the check that enforces each: for web, Web Vitals ([MOTION §1](../ui-ux-architect/MOTION.md#1-budgets)), a JavaScript size per route, supported browsers and widths; for native apps, cold-start time, frame drops/jank, binary or install size, and minimum supported OS version/API level; across all targets, WCAG 2.2 AA (and platform equivalents), languages, test levels (unit for logic, integration by role, e2e for top flows), error reporting and analytics.

## 10. Delivery order

Order by risk: first a thin slice of the hardest flow through every layer, deployed; then the shell and tokens; then flows by value. Each step ends in something that can be opened and judged. List open questions and the decisions expensive to reverse; record those as ADRs per [docs-architect](../../workflows/docs-architect/SKILL.md).

Task breakdown beyond this is [feature-planner](../../workflows/feature-planner/SKILL.md); review the result with [app-reviewer](../../quality/app-reviewer/SKILL.md) and run the generator/evaluator loop in [AGENTIC_DESIGN](../ui-ux-architect/AGENTIC_DESIGN.md).
