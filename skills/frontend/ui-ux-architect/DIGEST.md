# ui-ux-architect (digest)

Accessible, responsive UI standards: WCAG 2.2 AA, Radix + Tailwind 4 + shadcn/ui, tokens, states, motion, mobile/native craft.

## Always-on rules
- WCAG 2.2 AA: semantic HTML (`<button>`, not `<div onClick>`), keyboard-operable + visible focus, 4.5:1 text / 3:1 UI contrast, `<label htmlFor>`, ARIA only as needed (`aria-label`, `aria-hidden`).
- Respect `prefers-reduced-motion`: functional 100-300 ms `transform`/`opacity` motion; CSS/WAAPI first, `motion/react` (`LazyMotion` async `domMax`, no SSR `initial={{ opacity: 0 }}`), GSAP for timelines; scoped View Transitions (`data-vt`), `::details-content` accordions; one lib, INP <= 200 ms, CLS <= 0.1.
- Never patch a shared library from an app: classify as proposal (with count), app look, app bug, or contract question.
- Radix + Tailwind 4 + shadcn/ui recipes (in-repo). Semantic OKLCH tokens, 4 px scale, one surface grammar per theme, shared control-height token (44 px coarse pointers).
- Layout: one primary job/action/archetype per view; no duplicate shell/body titles, stacked dividers, or double card-table borders; `gap-*` over `space-y-*`; single mobile row padding owner; explicit mobile table layout; `relative overflow-x-auto` around `sr-only` captions; fold lone phone toggles; no 320 px page scroll.
- Decouple 44 px / 48 dp hit slop from small icon boxes (24 px min, WCAG 2.5.8). Set `scroll-margin-top` to clear sticky headers; keep `selected` vs `hovered` state separate (`hovered ?? selected`). Use `@container` when container width drives shape.
- Phone & native: 3-5 bottom destinations (hub over bare "More"), bottom-third primary action, one-open swipe rows (haptics + a11y actions + tap-through), sheets for tasks / dialogs for decisions, keyboard clears field/submit, offline + retry.
- Size-class layouts (never device/orientation); keep web/native phone vocabulary and budget aligned (only chrome/capabilities differ; keep screen maps consistent). Map semantic tokens to platform roles and shapes (M3 defaults); sharp brand stays on brand layer.
- Test web 320/375/768/1280/1920, native size classes, 200% text scale, light/dark, high contrast, RTL, keyboard, touch, pointer, reduced motion; verify in browser/axe (0 AA violations; Lighthouse >= 95 where CI runs it, subset of axe).
- Four states: loading, error (aggregate sibling failures into one notice + Retry, correlation ID, no stacks), empty (no duplicate CTAs), success (no controls nested in row buttons). Emphasize exceptions; discoverable scope switchers; peer-filtered pickers.
- Forms: blur validation, `aria-describedby` errors, preserve input, `aria-disabled="true"` on pending submit. URL keeps state; undo beats confirm. One SVG icon set (Lucide); `<html lang>`; i18n-ready.
- Agentic design splits generator and evaluator (criteria first, inspect running app). AI UX favors supervision over chat; browser IDEs add Tab-trap escape, `inert` modals, `412` merge, `forced-colors`.

## Hard constraints
- Never `<div onClick>` where `<button>` belongs; never icon fonts; never `disabled` on a pending submit (`aria-disabled="true"`).

Full guide: invoke the ui-ux-architect skill.
