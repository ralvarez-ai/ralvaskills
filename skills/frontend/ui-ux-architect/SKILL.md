---
name: ui-ux-architect
version: 1.13.3
description: UI/UX standards for web, mobile and desktop - layout, visual hierarchy, user flows, motion, WCAG 2.2 AA, design tokens, loading/error/empty/success states, adaptive platforms and size classes, mobile app craft (navigation, gestures, reach, keyboards, offline), cross-platform token mapping, agentic AI interfaces, browser IDEs, generator/evaluator design loops. Use when designing, building or reviewing screens, flows or components, or a design system across form factors. To audit a running app use app-reviewer.
---

# UI / UX Architecture

Implementation-level standards for accessible, consistent, responsive frontends. Implements the *what* and *how*; framework-specific *where* lives in [react-architect](../../frameworks/react-architect/SKILL.md) and [nextjs-architect](../../frameworks/nextjs-architect/SKILL.md). Component recipes, token templates, and testing setup in [RECIPES.md](RECIPES.md). Pinned dependencies in [STACK.md](STACK.md).

**Precedence:** the product's own design system, then this skill's defaults. Where installed, `frontend-design` helps with direction on new work and `make-interfaces-feel-better` with polish; neither overrides a product's system.

## Design craft - read the file that matches the work

Each ends with review checks. For a whole screen, read every file the work touches.

| Work | File |
|---|---|
| Arranging a screen: archetypes, shell, grid, spacing, responsive, density | [LAYOUT.md](LAYOUT.md) |
| Look: hierarchy, type, color, depth, imagery, states, interface wording | [VISUAL.md](VISUAL.md) |
| Task flows: information architecture, navigation, forms, feedback, recovery | [FLOW.md](FLOW.md) |
| Feel: motion, responsiveness, perceived speed, scrolling, transitions | [MOTION.md](MOTION.md) |
| Mobile and native app craft: navigation model, thumb reach, gestures, sheets, phone forms, keyboard, offline states, mobile accessibility, device verification | [MOBILE.md](MOBILE.md) |
| Platform and form factor: web phone/tablet/desktop, Android, iOS/iPadOS, macOS, Windows/Linux, cross-platform; size classes, insets, input, token mapping | [PLATFORMS.md](PLATFORMS.md) |
| Agentic loop: separate generator and evaluator, criteria, context, build/review/improve | [AGENTIC_DESIGN.md](AGENTIC_DESIGN.md) |
| Agentic AI product UX: supervision over chat, modes, autonomy dial, HITL checkpoints, steering, rewind, context chips, streaming scroll | [AI_UX.md](AI_UX.md) |
| Browser IDE and file-editor craft: engine choice, multi-pane shell, safety signaling, Tab focus-trap escape, optimistic merge, inline diffs, forced-colors | [IDE.md](IDE.md) |

To audit an existing site or app end to end, use [app-reviewer](../../quality/app-reviewer/SKILL.md); to plan a new one, [app-planner](../app-planner/SKILL.md).

## 1. Accessibility floor - WCAG 2.2 AA

Non-negotiable. Every shipped component meets WCAG 2.2 Level AA; AAA where reasonable.

- **Semantic HTML first.** A `<button>` is a button; a `<div onClick>` is a bug. `<nav>`, `<main>`, `<article>`, `<aside>`, `<header>`, `<footer>` mark landmarks.
- **Every interactive element is keyboard-operable.** `Tab` to focus, `Enter`/`Space` to activate, `Escape` to dismiss, arrow keys inside composite widgets. No mouse-only behavior.
- **Visible focus indicator on every focusable element.** Don't `outline: none` without replacing it (in Tailwind v4, never use `outline-none` with a shadow ring; use `focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-offset-2` or `focus-visible:outline-2 focus-visible:outline-offset-2`).
- **Color contrast** ≥ 4.5:1 for normal text, ≥ 3:1 for large text and UI components. Enforced by `axe-core` in CI; rejected at build.
- **Form labels.** Every `<input>` has a `<label htmlFor>`; placeholder text is *not* a label.
- **ARIA only when semantic HTML can't say it.** `aria-label` for icon-only buttons, `aria-describedby` for inline help, `role="alert"` for live announcements. Don't sprinkle `role="button"` - write `<button>`.
- **`prefers-reduced-motion`** respected - Tailwind: `motion-safe:` / `motion-reduce:` variants. Disable parallax, autoplay, large transitions for users who request it.

## 2. Component primitives - Radix + Tailwind + shadcn/ui

Don't reinvent dialogs, dropdowns, popovers, comboboxes. Modern accessibility is hard; let primitives do the keyboard/ARIA work.

- **[Radix UI](https://www.radix-ui.com/)** - headless, unstyled, accessible primitives. Focus management, keyboard nav, ARIA wiring all done.
- **Tailwind CSS 4** - utility-first styling on top of Radix. Variables-based theme system, design tokens via CSS custom properties.
- **shadcn/ui** - copy-paste component recipes (Radix + Tailwind). **Components live in your repo, not as a dep**; you own and adapt them.
- **Why not MUI / Mantine / Chakra?** Great but opinionated; harder to evolve a custom design system; ship more JS. Radix + Tailwind gives full control with smaller bundles.

Wrapper example (Dialog) in [RECIPES §1](RECIPES.md#1-radix--shadcn-dialog-wrapper).

## 3. Design tokens

Centralize every visual decision as a token. Components reference tokens; tokens evolve in one place.

- **Semantic over literal names.** `--color-primary` not `--color-blue-500`. Lets you change the palette without rewriting every component.
- **OKLCH for color.** Perceptually uniform, future-proof, supports wider gamuts.
- **Dark mode via CSS variables** - flip a few tokens, every component follows.
- **Spacing scale based on 4 px** (or 8 px). Don't introduce one-off values; reuse `--spacing-N`.
- **Type scale** centralized in tokens too (`--text-sm`, `--text-base`).
- **Control height token** shared across buttons, icon buttons, inputs and segmented tracks (matching outer track height to option height plus padding), so `@media (pointer: coarse)` can scale targets to 44 px without changing component classes. Avoid hardcoded fixed heights on interactive controls.
- **One estate-level catalogue.** When several apps or surfaces share a library, keep a single registry of style layers, palettes and themes (name, selector, source path, status) beside the package. Apps layer only their domain roles; they never fork a shared layer or copy a palette between surfaces, and an override names the package gap it covers.

Full `@theme` template in [RECIPES §2](RECIPES.md#2-tailwind-4-theme-inline-design-tokens).

## 3b. Shared component libraries - who owns a look

Apps often consume one shared component library and add their own screens and stylesheets. When an app's screen looks
wrong against the library, pick one route and write the evidence down:

- **Proposal to the library**: the library lacks a variant the app builds by hand in several places. Count the
  copies across files first; a count is evidence, a preference is not.
- **Documented app look**: a deliberate app-only look. Name it and keep it in the app.
- **App bug**: the app applied a library class or token wrongly. Fix the app.
- **Contract question**: two sides disagree on a value (a text size in pixels against a scale in rem). Ask the owner of
  the contract; do not change either side silently.

Never patch the library's files from an app, and never override a library role inside a component. Overrides of a
library token live in one token file, once, with a comment.

## 4. Responsive - mobile-first, container queries when shape matters

Rules in [LAYOUT §6](LAYOUT.md#6-responsive). Mobile-first; touch targets 44×44 px on coarse pointers, 24×24 minimum everywhere. Across web phone/tablet/desktop, Android, Apple and desktop platforms, choose layout from available space or size class, not device or orientation, and map shared tokens to native roles: [PLATFORMS.md](PLATFORMS.md). For a native or mobile web app, the touch craft (navigation model, gestures, reach, keyboard, offline) is [MOBILE.md](MOBILE.md).

## 4b. Agentic design loop

Define criteria before generating, keep generation and evaluation in separate roles, give the agent the product's flows, platform matrix, tokens and real content as context, and evaluate the running product with screenshots and flows rather than source claims: [AGENTIC_DESIGN.md](AGENTIC_DESIGN.md). `AGENTIC_DESIGN.md` governs *designing with agents*; for *interfaces inside agentic products*, read [AI_UX.md](AI_UX.md), and for *browser IDEs and file-editor craft*, read [IDE.md](IDE.md).

## 5. The four required states - loading, error, empty, success

Every UI surface that touches data has four states. Build all four; don't pretend the success path is enough.

- **Loading** - skeletons for content, spinners for "button doing something", `aria-busy="true"`, no flashes under 300 ms.
- **Error** - plain language, retry button, correlation ID visible, no stack traces, different shape per error class (network/auth/validation). When multiple sibling sections share one failing dependency, aggregate them into one top-level outage notice with a single Retry and calm unavailable placeholders per section (disabling dependent actions) instead of stacking duplicate error cards.
- **Empty** - first-time empty differs from filtered empty; action always present. Don't duplicate header actions while the empty state already owns the primary CTA.
- **Success** - tables semantic, cursor pagination, refetch indicator. Never nest interactive controls (such as selection checkboxes) inside a row-click `<button>`, and avoid empty column headers for selection cells.
- **Separate hover and click selection state** on cross-highlighted tables, trees, and split panels (`const active = hovered ?? selected`), so `pointerleave` never cancels a click selection.
- **Clear sticky headers on scroll:** set `scroll-margin-top` on focusable/interactive anchors, pills, and detail cards beneath sticky headers so scrolled-to targets keep their full WCAG 2.5.8 `target-size`.

Full shape contracts in [RECIPES §3](RECIPES.md#3-required-ui-states---shape-contract).

## 6. Forms

Rules in [FLOW §5](FLOW.md#5-forms-and-input).

## 7. Motion

Rules, timings and performance budgets in [MOTION.md](MOTION.md). Motion libraries and when each earns its place: [MOTION §9](MOTION.md#9-motion-libraries).

## 8. Icons

- **One icon set per project** - mixing sets reads as instability. [Lucide](https://lucide.dev) is the modern default.
- **`aria-hidden="true"` on decorative icons.** **`aria-label` on icon-only buttons.**
- **SVG sprites or per-icon components**, never icon fonts. Fonts cause FOIT and a11y issues.

## 9. Internationalization (when in scope)

- **`<html lang="...">`** always set, even for English-only apps.
- **All copy through a translation function** if i18n is on the roadmap - `t("user.greeting")` even before there's a second language.
- **Directionality:** RTL via `dir="rtl"` and CSS logical properties (`margin-inline-start` not `margin-left`). Tailwind 4's logical-property utilities cover this.
- **Date / number / currency formatting** via `Intl.DateTimeFormat`, `Intl.NumberFormat`.

## 10. Testing the interface

Use what the project already has; these are the defaults when it has none.

| Job | Tool |
|---|---|
| Logic and components | Vitest + Testing Library, queried by role |
| End-to-end on top flows | Playwright Test |
| Accessibility rules | `@axe-core/playwright` |
| Visual regression, shared components and key screens only | Playwright `toHaveScreenshot`, or Vitest browser mode `toMatchScreenshot` |
| Native app screens | Roborazzi for Compose ([android-architect §8](../../frameworks/android-architect/SKILL.md#8-accessibility-theming-and-screenshot-matrix)), platform snapshot tests, and a real-device pass ([MOBILE.md §9](MOBILE.md#9-verification-on-a-device)) |
| API mocking | MSW, adopted when the project next needs mocks |
| Performance, public pages | Lighthouse on a production build |

Screenshot baselines are rendered in one pinned environment (fonts and browser build differ between machines), and each changed baseline is looked at before it is accepted. Do not send screens to a hosted visual testing service without the owner's approval.

### Accessibility

- **`axe-core`** integrated into Vitest tests + Playwright e2e. Zero WCAG 2.2 AA violations before merge.
- **Manual keyboard pass** on every new component - tab through, activate every control, no mouse.
- **Screen reader pass** on critical flows - NVDA or VoiceOver.
- **Color contrast checker** for every design token decision.
- **Lighthouse a11y score** ≥ 95 where CI already runs Lighthouse. Its accessibility audits are a subset of axe, so it never replaces axe.
- **Verify rendered state in a browser.** A claim about accessible names, focus rings, contrast or layout comes from a browser or axe, never from counting matches in source.

Test scaffolds (Vitest + Playwright) in [RECIPES §5](RECIPES.md#5-accessibility-testing-setup).

## 11. Design system maturity ladder and platform matrix

Where a project sits informs how much investment is justified. Five levels from ad-hoc Tailwind to a documented system with visual regression tests - full ladder in [RECIPES §4](RECIPES.md#4-design-system-maturity-ladder). A product on more than one form factor also keeps a target matrix (`PLATFORMS.md` §1) and checks platform conformance (`PLATFORMS.md` §5) before calling a screen done.

- **Start at Level 1** (shared primitives in `components/ui/`) for any non-throwaway project.
- **Climb to Level 2** (centralized tokens) when more than one developer touches styles.
- **Level 4 has two tiers:** a **Library Storybook / `:catalog`** for every shared UI kit (web or Compose), and an **App Storybook / `:catalog`** for multi-route apps to unify kit primitives, domain components, states, and live style/shell comparisons instead of proliferating HTML mockups ([mockup-architect](../mockup-architect/SKILL.md)).

## 12. Cross-skill ties

- [kotlin-architect](../../languages/kotlin-architect/SKILL.md#11-ui-mockups-and-redesign-limits) - Compose token mapping, Android mockups and redesign limits. Design rules live here ([MOBILE.md](MOBILE.md)); that section keeps the mockup workflow.
- [android-architect](../../frameworks/android-architect/SKILL.md) - Compose mechanics, theming APIs, TalkBack semantics and the Roborazzi matrix that implement the rules in [MOBILE.md](MOBILE.md) and [PLATFORMS.md](PLATFORMS.md).
- [mockup-architect](../mockup-architect/SKILL.md) - mockup rounds, native screenshot baselines and verification.
- [app-planner](../app-planner/SKILL.md) and [app-reviewer](../../quality/app-reviewer/SKILL.md) - planning and the evaluation/review loop.
- [react-architect](../../frameworks/react-architect/SKILL.md) - client component patterns, hooks, state. This skill is what they render.
- [nextjs-architect](../../frameworks/nextjs-architect/SKILL.md) - server-component shells, server actions, image / font / metadata APIs.
- [rest-api-architect §7](../../protocols/rest-api-architect/SKILL.md#7-error-contracts---rfc-9457-problem-details) - error contracts the UI consumes; correlation IDs surfaced in error states.
- [security-reviewer](../../quality/security-reviewer/SKILL.md) - security headers (CSP), no stack traces in error UI, no PII in URLs.
- [observability-architect §5](../../infra/observability-architect/SKILL.md#5-correlation-rules) - correlation IDs visible in the UI so support can match logs.
- [logic-cleaner](../../refactoring/logic-cleaner/SKILL.md) / [code-design-refactor](../../refactoring/code-design-refactor/SKILL.md) - same rules apply to component code as any other code.

## 13. CSS cascade, focus and kit i18n traps (December 2026)

- **Never redefine `:root` tokens on `body`.** A `body { --control-h: … }` override silently beats the root token on every media query and theme; declare tokens on `:root` (attribute selectors for themes/styles) only. A 44px mobile `--control-h` regressed to 40px this way.
- **Put base `:root` defaults before `[data-theme="..."]` overrides.** A later `:root` block overrides an earlier theme attribute block at equal specificity and silently replaces a palette (five of ten palettes were wiped once).
- **Check non-text contrast (`>= 3:1`, WCAG 1.4.11) on raised surfaces**, not only the page background: control borders and focus rings sit on cards and elevated panels. A border that passes on the page can fail at 2.73:1 on a dark card.
- **Route-change focus on `main h1:focus`:** moving focus to `<main><h1>` on client navigation is right for screen readers, but suppress the visible outline on the non-interactive programmatic heading (`main h1:focus { outline: none }`) and keep `:focus-visible` on every interactive control.
- **Shared UI kits must expose injectable copy/labels** (provider or per-component prop) for close buttons, pagination/row counts, bulk selection, undo toasts, filters and empty/error defaults. Hard-coded English copy forces localized consumers to fork the kit. A `UiLabelsProvider` with per-key English defaults is the reference shape.
- **Audit a shared kit before blaming an app:** when two apps re-implement the same primitive (tab strip, filter drawer, theme toggle, outage notice), promote it to the kit instead of letting copies drift.
