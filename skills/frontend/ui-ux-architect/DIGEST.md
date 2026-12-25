# ui-ux-architect (digest)

Implementation standards for accessible, consistent, responsive frontends: WCAG 2.2 AA, Radix + Tailwind 4 + shadcn/ui, tokens, states, forms, motion, icons, mobile/native craft, testing.

## Always-on rules

- WCAG 2.2 AA floor: semantic HTML (`<button>`, not `<div onClick>`), keyboard-operable with visible focus (`outline: none` only with replacement), contrast 4.5:1 text / 3:1 large & UI, `<label htmlFor>` (not placeholder), ARIA only when HTML cannot say it (`aria-label` on icon buttons, `aria-hidden` on decorative icons).
- Respect `prefers-reduced-motion`. Motion is functional (100-300 ms, `transform`/`opacity`); CSS/WAAPI first, Motion (`motion/react`) for React, GSAP for bespoke timelines/ScrollTrigger/SVG; one library, lazy-loaded, INP <= 200 ms, CLS <= 0.1.
- Shared libraries are never patched from an app: classify looks as a library proposal (with count), documented app look, app bug, or contract question.
- Radix primitives + Tailwind 4 + shadcn/ui recipes (in-repo). Semantic OKLCH tokens, 4 px spacing scale, one surface grammar per theme, and a shared control-height token scaling to 44 px on coarse pointers.
- Layout & chrome: one primary job/action/archetype per view; no duplicate shell/body titles, stacked dividers, or double table borders inside cards; `gap-*` over `space-y-*`; single padding owner per mobile list row; explicit mobile layout for wide tables; `relative overflow-x-auto` around `sr-only` captions; fold lone phone utility toggles into existing rows; no horizontal page scroll at 320 px.
- Decouple hit targets from visible icon boxes (44 px / 48 dp slop without oversized bordered squares; 24 px min, WCAG 2.5.8). Use container queries when shape depends on container width.
- Phone & native: 3-5 bottom destinations (grouped hub over bare "More" lists), primary actions in bottom third, swipe rows one-open at a time with haptics + screen-reader actions + tap-through, sheets for tasks / dialogs for decisions, keyboard clears field and submit, offline + retry everywhere.
- Size-class layouts (never device/orientation): Android compact/medium one pane, expanded list-detail, large/XL desktop; Apple compact/regular axes. Test web 320/375/768/1280/1920, native size classes, 200% text scale, light/dark, high contrast, RTL, keyboard, touch, pointer, reduced motion.
- Cross-platform parity: map semantic tokens to platform roles (CSS, Compose `MaterialTheme` + `shapes`, SwiftUI, Fluent). Keep web phone/native phone vocabulary and information budget aligned; let only chrome/capabilities differ, and keep screen maps consistent. Interactive surfaces take platform shapes (M3: sheet/dialog 28, FAB 16, card 12, chip 8, field 4, pill buttons); sharp brand marks stay on the brand layer.
- Agentic design separates generator and evaluator (criteria first, context up front, inspect running app, fix root causes, re-grade). Agentic AI UX favors supervision over chat (plan previews, risk-tiered HITL, steering/Stop, rewind, tool traces, non-hijacking scroll, context chips); browser IDEs add Tab-trap escape, `inert` modals, `412` conflict merge, `forced-colors`.
- Four data states: loading, error, empty, success. Aggregate sibling failures from one dependency into one notice + single Retry (plain language, correlation ID, no stack traces); emphasize exceptions over defaults; keep multi-valued workspace switchers discoverable; filter peer pickers to valid pairs; do not duplicate CTAs while empty; never nest controls inside row-click buttons.
- Forms: validate on blur; errors below input via `aria-describedby`; preserve input; `aria-disabled="true"` while submitting. URL keeps page/selection/filters/tab; undo beats confirm.
- One SVG icon set (Lucide default); `<html lang>` always; translate copy if i18n is planned.
- Verify rendered state in a browser or with axe (Vitest + Playwright, 0 WCAG 2.2 AA violations, Lighthouse a11y >= 95, manual keyboard pass). Level 1 primitives first; pinned visual regression baselines for shared components/key screens.

## Hard constraints

- Never `<div onClick>` where a `<button>` belongs.
- Never use icon fonts.
- Never use `disabled` on a pending submit button; use `aria-disabled="true"`.

Invoke the full skill when: designing or building screens, flows, components or a design system; need LAYOUT, VISUAL, FLOW, MOTION, MOBILE, PLATFORMS, AI_UX or IDE, recipes, tokens or test setup.

Full guide: invoke the ui-ux-architect skill.
