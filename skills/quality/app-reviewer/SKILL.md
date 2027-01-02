---
name: app-reviewer
version: 2.3.0
description: End-to-end live and source-first audit of websites, web apps, and native mobile apps (Android Compose and iOS SwiftUI) - screen/view consolidation and nested patterns, captures, flows, layout, edge-to-edge/IME, accessibility, performance, SEO, security surface, and design-system/contrast parity. Proposes ranked findings, never edits. Use when asked to review, audit, or critique a site, web app, or mobile app's screens, UX, navigation, layout, or styling.
---

# App Reviewer

Audits a product end to end - running captures, flows, and source-first UI/UX consolidation - across websites, web apps, and native mobile apps (Android Compose and iOS SwiftUI). Design rules live in [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md); this skill is the procedure and the report.

## Audit guides - read the file that matches the surface

| Work | File |
|---|---|
| Live web capture (`capture.py`), flows, measurements, stylesheet gate, design inventory, report rubric | [RECIPES.md](RECIPES.md) |
| Source-first web UI/UX audit: parallel feature slices, view consolidation, nested per-entry patterns, routing/UX hazards, CSS cascade traps, raised-surface contrast math (`scripts/audit_web_source.py`) | [WEB_UI.md](WEB_UI.md) |
| Native mobile audit (Android Compose and iOS SwiftUI): screen consolidation, nested mobile patterns, thumb/IME/optimistic-write UX, edge-to-edge insets, 200% font scale, TalkBack/VoiceOver, theme parity, Roborazzi/`adb`/`simctl` matrix, and source sweeps | [MOBILE.md](MOBILE.md) |

**Source-sweep entry order** (run only the sweeps matching your surface; each file cross-links the others):

1. **Web quick CSS/HTML leads** (raw hex/rgb, arbitrary sizes, `transition-all`, `<div onClick>`, `outline-none`): [RECIPES §6](RECIPES.md#6-source-sweeps).
2. **Web source-first deep audit & contrast math** (`scripts/audit_web_source.py`, `overflow-hidden` vs `sticky`, `100vh`, tablist/radiogroup, router redirects): [WEB_UI §5](WEB_UI.md#5-static-sweep-and-raised-surface-contrast-math).
3. **Native mobile (Compose / SwiftUI)** (raw colors, `Toast`, `rememberSaveable` secrets, insets, `LazyColumn`, SwiftUI safe-area/a11y): [MOBILE §7](MOBILE.md#7-source-sweeps-android-compose-and-ios-swiftui).

## 1. Ground rules

- **Propose, never edit.** Fixes are a separate task the user starts.
- **Evidence for every finding**: a screenshot, a measurement, a reproduction or `file:line`. A dead-code finding is confirmed by a whole-repository search first ([RECIPES §9](RECIPES.md#9-triage-before-reporting)). A claim about what renders comes from a browser, never from reading source.
- **Say what was not checked**, and why. An unrun check is not a pass.
- **Wait before you read a state.** Let transitions end and retries finish before judging focus, an error or a loading state: a focus ring read mid-transition, or an error judged before the request's retries, is a false finding. Confirm a focus or state claim with a screenshot taken after the wait.
- **Check the code before reporting a bug.** A behaviour that looks wrong may be deliberate: a fade on a scroll container is not clipping, and a reduced-motion branch is not missing motion. Read the code and the product's own notes first.
- **Judge against the product's own system first.** Its tokens, components and conventions are the standard; the house defaults fill the gaps. Taste alone is not a finding.
- **Careful with real systems**: use a test account and test data; do not submit, delete, pay or send on production. Ask before load or security testing.

## 2. Scope and inventory

Agree on three things, asking only what the repository cannot answer: which product and environment, which users and top tasks, and what prompted the review.

Then inventory: routes and their archetypes ([LAYOUT §2](../../frontend/ui-ux-architect/LAYOUT.md#2-page-archetypes)), framework and rendering mode per route, design system, roles and auth, languages, themes, supported devices, and the target platform/form-factor matrix ([PLATFORMS §1](../../frontend/ui-ux-architect/PLATFORMS.md#1-decide-the-target-matrix-first)).

On a large app, review the top tasks and one screen per archetype, and list what was sampled out.

## 3. Run it and capture

Start the app on mock or demo data when it has it, write one manifest (routes, widths, themes, sign-in, a `ready` selector per route) and run [scripts/capture.py](scripts/capture.py). Capture **320, 390, 768 and 1440** for overflow checks (320 px catches header truncation and clipped chips that 390 px misses); add 1920 where wide layouts matter. Check that Storybook's default root attributes and token layer match production `index.html`, and verify persistent chrome controls stay anchored when toggling collapsible navigation. Manifest and options in [RECIPES §3](RECIPES.md#3-capture).

For native apps, inspect committed snapshot baselines (e.g., Roborazzi) or capture live screens from the simulator, emulator, or device (`adb exec-out screencap -p`, `xcrun simctl io booted screenshot`, desktop window capture) using the matrix, source sweeps, and hardware-only checklist in [MOBILE.md](MOBILE.md). Do not claim a native screen renders cleanly from source alone.

**Spend tokens in this order:**

1. `report.md`: overflow, axe, console and request errors, small targets, layout shift. Clean routes are silent.
2. One contact sheet per width: layout, hierarchy, consistency across screens.
3. A single screenshot or crop, only for a screen the first two flagged or where small text matters.

Loading, empty and error states need forced responses ([RECIPES §4](RECIPES.md#4-forcing-states)), including simultaneous `503`s across sibling sections backed by the same dependency to catch stacked duplicate error banners. For PWAs, test offline reload resilience (`context.setOffline(true)`, reload, and assert the shell, cached session, and last data render instead of a sign-in or error wall). For a change that should not move the look, compare two captures pixel by pixel ([RECIPES §10](RECIPES.md#10-before-and-after)). A manifest worth keeping lives in the reviewed repository; captures never do.

## 4. Flows

Walk each top task three times: mouse, keyboard only, phone-sized touch. Apply [FLOW review checks](../../frontend/ui-ux-architect/FLOW.md#review-checks), unhappy paths included. The capture script never clicks: drive flows with Playwright CLI when installed ([RECIPES §7](RECIPES.md#7-driving-flows)).

## 5. Layout and visual design

Apply [LAYOUT review checks](../../frontend/ui-ux-architect/LAYOUT.md#review-checks), [VISUAL review checks](../../frontend/ui-ux-architect/VISUAL.md#review-checks) and [PLATFORMS conformance checks](../../frontend/ui-ux-architect/PLATFORMS.md#5-platform-conformance-checks) to the captures. Compare sibling screens side by side: inconsistency is only visible together. Name the problem and its effect on the user, not "looks dated". For the type, color, radius and control inventory of a design system, run [scripts/inventory.py](scripts/inventory.py) ([RECIPES §11](RECIPES.md#11-design-inventory)).

Also run these automated DOM and cascade checks alongside screenshots:

- **Clipped `<input>`** (`input.scrollWidth > input.clientWidth`): fixed-width date filters clip their placeholder and value; flag `w-40`-style inputs.
- **Duplicate shell controls**: count sidebar/rail collapse toggles; one control only.
- **Token cascade mismatch**: compare computed `:root` token values against `body` for the same token at each viewport and theme (`--control-h`, radii, colors); a `body` override hides media-query regressions.
- **Redundant single-CTA rows** and **decorative colored card top stripes**.

## 6. Motion and smoothness

Apply [MOTION review checks](../../frontend/ui-ux-architect/MOTION.md#review-checks) with CPU and network throttling. Screenshots cannot show this: record a trace or video, or say it was not checked.

## 7. Accessibility

Run axe on every captured screen and theme, then do by hand what it cannot: keyboard order and traps, focus visibility, names that make sense, zoom 200%, reduced motion, a screen reader pass on the main flow. On route changes, verify focus lands on `main h1` without a visible outline box while interactive `:focus-visible` styles still show. The bar is [ui-ux-architect §1](../../frontend/ui-ux-architect/SKILL.md#1-accessibility-floor---wcag-22-aa). Automated tools find only part of the problems; a clean run is not conformance.

## 8. Performance

- Measure LCP, CLS and a lab proxy for INP (Total Blocking Time) on the main routes against [MOTION §1](../../frontend/ui-ux-architect/MOTION.md#1-budgets). Lab numbers are not field data; use real-user data when it exists and say which you used.
- Check transfer and parsed JavaScript per route, request waterfalls, image and font weight, caching headers, third-party scripts.
- Measure a production build. A development server's numbers are meaningless.
- Server-side slowness goes to [performance-reviewer](../performance-reviewer/SKILL.md).

## 9. Discoverability (public pages only)

Title and description per page, one `h1`, canonical URL, `robots` and sitemap, social preview tags, structured data where it applies, content present without client JavaScript for pages meant to be indexed, real 404 status. Skip for apps behind sign-in and say so. For the deep procedure - scripted extraction on the built dist, live probes, and the sourced checklist - use [seo-reviewer](../seo-reviewer/SKILL.md); for AI-answer/citation readiness, pair with [aeo-reviewer](../aeo-reviewer/SKILL.md).

## 10. Security surface

Look at what the browser shows: secrets or keys in bundles and source maps, tokens in `localStorage` or URLs, missing security headers (CSP, HSTS, `frame-ancestors`), cookie flags, authorization enforced only by hiding UI, **placeholder links** (`href="#"` or placeholder brand text in shipped chrome), and **PII exposure** (flag raw emails or names in operator consoles, tables, audit logs, and screenshots unless masked - e.g. `o•••••@domain`, initials, `You` - or explicitly approved). Anything deeper, including PII/privacy handling, is a [security-reviewer](../security-reviewer/SKILL.md) pass.

## 11. Structure and code

Run the stylesheet gate on web sources ([RECIPES §8](RECIPES.md#8-stylesheet-gate)), run `scripts/audit_web_source.py` and the view-consolidation/CSS-cascade checks in [WEB_UI.md](WEB_UI.md) for source-first web audits, or run the Compose/SwiftUI sweeps and screen-consolidation checks in [MOBILE.md](MOBILE.md) for native mobile apps. Triage each finding before reporting it ([RECIPES §9](RECIPES.md#9-triage-before-reporting)). Check the code against the framework's skill ([react](../../frameworks/react-architect/SKILL.md), [nextjs](../../frameworks/nextjs-architect/SKILL.md), [astro](../../frameworks/astro-architect/SKILL.md), [android](../../frameworks/android-architect/SKILL.md)): boundaries, data fetching, state placement, duplicated components that should be one, hand-written styles where a token exists, tests on the top flows. Report what makes the next change expensive. Dead code and duplication in depth: [codebase-hygiene-reviewer](../codebase-hygiene-reviewer/SKILL.md).

## 12. Report

Format and severity rubric in [RECIPES §1](RECIPES.md#1-report-format). Rules:

- **Verdict first**, then findings ranked by effect on users.
- **Group by root cause**: one finding for "no spacing scale", not forty.
- **Each finding**: severity, area, where, evidence, effect, fix, rough effort.
- **Include what works**, so a fix does not remove it.
- **Order the fixes**: quick wins, then shared causes (tokens, components), then structural work. For consolidation and refactoring audits, group findings into **High Impact / Quick Wins** vs **Larger Refactors** with a consolidation matrix ([WEB_UI §6](WEB_UI.md#6-source-first-report-template), [MOBILE §8](MOBILE.md#8-report-format-and-hardware-only-checklist)), and triage against existing items in the project's backlog.
- **Run the evaluator loop when iterating:** separate review from generation, grade each iteration against the written criteria, send detailed failing evidence to the change task, and re-capture after fixes ([AGENTIC_DESIGN](../../frontend/ui-ux-architect/AGENTIC_DESIGN.md)).
