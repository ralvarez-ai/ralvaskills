# ui-ux-architect (digest)

Implementation standards for accessible, consistent, responsive frontends: WCAG 2.2 AA, Radix + Tailwind 4 + shadcn/ui, design tokens, four UI states, forms, motion, icons, mobile and native app craft, testing.

## Always-on rules

- Every shipped component meets WCAG 2.2 AA. Semantic HTML first; a `<button>` is a button.
- Every interactive element is keyboard-operable with a visible focus indicator. Do not `outline: none` without a replacement.
- Contrast: 4.5:1 for normal text, 3:1 for large text and UI components.
- Every input has a `<label htmlFor>`. Placeholder text is not a label.
- ARIA only where semantic HTML cannot say it. `aria-label` on icon-only buttons; `aria-hidden` on decorative icons.
- Respect `prefers-reduced-motion`. Motion is functional only; 100-300 ms; no movement under reduce.
- Motion libraries: CSS/WAAPI first; Motion (`motion/react`) is the React default (layout, exits, gestures, springs, scroll); GSAP only for bespoke timelines/ScrollTrigger/SVG; anime.js for vanilla/SVG once it settles. One library per project, lazy-loaded, reduced motion honored.
- A shared library is never patched from an app: each look is a library proposal (with a count), a documented app look, an app bug, or a contract question.
- Use Radix primitives, Tailwind 4, and shadcn/ui recipes. Components live in your repo.
- Centralize visual decisions as semantic design tokens (OKLCH colors, 4 px spacing scale).
- Mobile-first; container queries when layout depends on the container; touch targets 44×44 px, 24×24 minimum (WCAG 2.5.8).
- On a phone: three to five primary destinations in a bottom or tab bar, primary actions in the bottom third, every gesture has a tap equivalent, sheets for tasks and dialogs for decisions, the keyboard covers neither the focused field nor the submit, and offline and retry exist on every data surface.
- Choose layout from size class or container width, never device type or orientation. Android: compact/medium one pane, expanded list-detail or supporting panes, large and extra-large for desktop. Apple: compact/regular on both axes. Replace layout components, do not stretch them.
- Test every target surface: web at 320, 375, 768, 1280 and 1920 px; Android compact to extra-large; Apple both size classes; 200% text scale, dark/light, high contrast, RTL, keyboard, touch, pointer and reduced motion.
- Map semantic tokens to platform roles (CSS, Compose `MaterialTheme` including `shapes`, SwiftUI, Fluent); share brand and navigation model, keep system controls, gestures, pickers and chrome native.
- Shape and elevation are platform tokens: use the platform scale and component defaults (Material 3: sheet/dialog 28, FAB 16, card 12, chip 8, field 4, full-pill buttons). Sharp brand marks/charts/hairlines stay on the brand layer; interactive surfaces take platform shapes. Never zero platform component shapes by default.
- Agentic design separates generator and evaluator: write criteria first, give context, evaluate the running product with screenshots and flows, fix root causes and re-grade. A generator never approves its own screen.
- Agentic AI UX favors supervision over raw chat (plan previews, risk-tiered HITL gates with editable payloads, steering and Stop, turn rewind, collapsible tool traces, non-hijacking scroll, removable context chips); browser IDEs add Tab-trap escape (`Esc`/`Ctrl+M`), `inert` modals, `412` conflict merge, and `forced-colors` fallbacks.
- Every surface that touches data has loading, error, empty and success states.
- Error UI: plain language, retry, visible correlation ID, no stack traces.
- Forms: validate on blur; errors below the input via `aria-describedby`; disable submit with `aria-disabled`.
- One icon set per project (Lucide default); SVG, not icon fonts.
- Set `<html lang>` always. Route copy through a translation function if i18n is planned.
- Test: axe-core in Vitest and Playwright with zero WCAG 2.2 AA violations; Lighthouse a11y 95 or higher; manual keyboard pass.
- Start at maturity Level 1 (shared primitives in `components/ui/`).
- One primary job and one primary action per view; same kind of screen, same layout archetype.
- Spacing and type come from a scale; no horizontal page scroll at 320 px.
- The URL keeps page, selection, filters and tab; undo beats confirm; errors preserve input.
- Animate to explain a change, preferring `transform` and `opacity`; INP 200 ms or less, CLS 0.1 or less.
- Verify rendered state in a browser or with axe, not from source.
- Visual regression only for shared components and key screens; baselines from one pinned environment.

## Hard constraints

- Never `<div onClick>` where a `<button>` belongs.
- Never use icon fonts.
- Never use the `disabled` attribute on a pending submit button; use `aria-disabled="true"`.

Invoke the full skill when: designing or building screens, flows, components or a design system; need LAYOUT, VISUAL, FLOW, MOTION, MOBILE, AI_UX or IDE, the component recipes, token template or test setup.

Full guide: invoke the ui-ux-architect skill.
