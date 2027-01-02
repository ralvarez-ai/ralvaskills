# Web UI Source-First Audit

Source-first audit of an existing web app's views, information architecture, interactions, layout, and design system. Part of [SKILL.md](SKILL.md); complements live browser verification, axe, flows, and CWV in [RECIPES.md](RECIPES.md) and the design standards in [ui-ux-architect](../../frontend/ui-ux-architect/SKILL.md).

## 1. Parallel discovery and inventory

Map the app before judging any single screen:

1. **Shell, routes, and tokens.** Read the root layout/shell, route tree (including redirects and lazy wrappers), navigation definitions, global CSS/token files, HTML entry (`viewport`, `theme-color`, font loading, init script), and bundler/PWA config.
2. **UI primitive boundary.** Inventory local UI wrappers alongside any shared design-system package so you can separate app bugs from upstream kit gaps and obsolete shims.
3. **Prior context.** Read existing design notes, reviews, and pending items in the project's backlog for the web surface so findings link to prior decisions.
4. **Parallel feature-slice audits.** On multi-workspace apps, split feature folders into 2 to 4 independent read-only slices (for example: catalog/inventory, sales/procurement/finance, settings/admin/auth/shared UI) and inspect every slice against sections 2 through 5 in parallel.

Slice brief template:

```markdown
Audit the web app's <Slice Name> feature slice in `<abs_src_path>`:
- Files: <glob list of feature dirs and route files>
Read live source code (do not assume old reviews are still accurate). Check:
1. View consolidation & IA: tabs/subtabs, redundant routes vs inline/drawer/expandable alternatives, dead/stub actions, duplicate modals, write-only sections.
2. UX & interactions: loading/error/empty/success states (incl. sibling error aggregation), filters/search (desktop & mobile), form bugs (refetch wipe, stale guards, currency/unit errors, silent validation), keyboard/ARIA/focus, URL sync, permission gates on UI and queries.
3. UI, layout & visual hierarchy: breakpoints (320/390/768/1024/1280/1440), table vs mobile card parity, repeated ad-hoc UI, single-CTA rows, decorative borders.
4. Styling & design system: hardcoded colors/palette classes, arbitrary brackets, raw HTML controls vs components/ui, outline-none, transition-all, space-y-*, div onClick, files >300 lines.
Cite exact `file:line` refs. Propose only; do not edit. Stay under 1200 words.
```

Reserve one slice specifically for shell, layout chrome, routes, shared UI primitives vs upstream kit, tokens/fonts/PWA config, static sweeps, and backlog reconciliation.

## 2. View consolidation and nested per-entry patterns

Hunt for fragmentation, redundant navigation depth, and wasted transitions:

- **Ghost or half-merged views.** Check routes and deep links where a redirect lands on a flattened tab bar that highlights one label while rendering another sub-view, or where a view becomes unreachable after clicking away.
- **Double tab strips and redundant hubs.** Flag stacked tab bars, duplicate Account vs Settings controls, repeated navigation links, and dead toggles.
- **Full routes for lightweight details.** Flag dedicated detail routes that render only 1 to 2 small cards or duplicate a section already shown on a parent record.
- **Duplicate modals and workflows.** Spot near-identical create/edit modals or auth flows across sibling screens that should share one component.
- **Stub interactions and dead toolbar controls.** Flag draggable cards whose drop handler only shows a toast, redundant row action columns alongside clickable rows, and global period/view toggles ignored by the active tab.
- **Permission and redirect continuity.** When recommending merges, redirect legacy URLs cleanly (preserving meaningful query parameters), scope write/read permission checks to each merged panel so partial-permission users never hit `403`-inducing controls, and keep desktop table and mobile card actions equivalent.

Nested per-entry pattern decision matrix:

| Entry need | Pattern | Keyboard & focus | URL state | Anti-pattern to avoid |
| --- | --- | --- | --- | --- |
| 1-3 quick actions (toggle, copy, advance, adjust) | Inline control or `...` menu | Focus returns to trigger on close | Optional | Full route or modal for one click |
| Short metadata, breakdown, or single-field edit | Expandable row / disclosure | `<button aria-expanded>` toggles panel | Usually ephemeral | Stacking nested bordered cards inside `<details>` |
| Create/edit/inspect secondary record while keeping list filters | Slide-over drawer / side sheet | Trap focus, Escape closes, return focus | Optional `?selected=<id>` | Stacking a second modal over a drawer |
| Frequent triage across rows on wide screens (`xl+`) | Split-pane master-detail + drawer `<xl` | Keep selected row highlighted; single-click switch | `?selected=<id>` recommended | Keeping an unused layout shell or forcing 2 clicks |
| Multi-tab record, complex form, or shareable permalink | Dedicated route | Move focus to `<main>`/`<h1>` without visible outline box | Path param + `?tab=` | Cramming long multi-step flows into a modal |

## 3. Web UX, interaction, routing, and accessibility

Check every route and interactive flow for silent failures and friction:

- **Four async states and outage aggregation.** Verify loading skeletons, error states with retry, first-run vs filtered empty states, and success feedback. Flag views where one failing sibling query traps an entire screen in a skeleton, or where multiple sibling sections stack duplicate error boxes instead of aggregating into one top-level outage notice.
- **Routing and URL state.** Flag redirect routes that mount components before redirecting (`<Navigate />` instead of `beforeLoad` redirect), manual `React.lazy` wrappers that defeat route preloading, missing `notFoundComponent`, and filters/tabs stored only in local state or wiped when changing tabs.
- **Permission gates on UI and queries.** Check both mutation controls (edit cells, bulk bars, cancel/delete buttons) and background/cross-domain queries so read-only users never hit avoidable `403` errors or stage actions they cannot submit.
- **Form, currency, and mutation hazards.**
  - Form resets triggered by unstable inline object props during background refetches.
  - Confirmation inputs (type-to-confirm gates) retaining stale typed words after cancel or submit.
  - Multi-currency or unit corruption (sending raw secondary-currency values as base USD, hardcoded zero costs).
  - Unconfirmed destructive deletes, ignored API `{ error }` fields, silent early returns on invalid input, empty-ID queries lacking `enabled`, and silent client-side fan-out caps.
- **Composite keyboard widgets and ARIA.** Verify `role="tablist"` and `role="radiogroup"` implement arrow-key navigation (plus Home/End and roving `tabIndex`), never nest interactive controls inside row buttons, avoid `<div onClick>` without keyboard semantics, label scrollable table wrappers (`role="region"` + `aria-label` + `relative`), and match focus outlines with Tailwind v4 `outline-hidden` rather than `outline-none` (which vanishes in Forced Colors mode).

## 4. UI, layout, responsive parity, and CSS cascade

- **Breakpoint reflow (320 / 390 / 768 / 1024 / 1280 / 1440 px).** Check for desktop-only controls that silently vanish or collapse into read-only duplicates on tablet/phone, clipped headers or duplicate search boxes in filter drawers, and abrupt side-rail insertions that jump data grids.
- **Table vs mobile card parity.** Compare desktop columns against narrow stacked rows: missing actions, dropped status cues, unsorted mobile lists, inconsistent currency formatting, and missing `overflow-x-auto` wrappers on compact tables or chart labels that collide on negative/dense series.
- **CSS cascade traps.**
  - `overflow-hidden` on an ancestor flex column silently breaking `position: sticky` on headers and inspectors (replace with `overflow-x-clip`).
  - `100vh` / `min-h-screen` cutting content under mobile browser bars (prefer `100dvh` / `min-h-dvh`).
  - Missing `viewport-fit=cover` when using `env(safe-area-inset-*)`.
  - Missing `scroll-padding-top` beneath sticky headers (WCAG 2.4.11).
  - `space-y-*` collapsing silently when children carry `m-0` (prefer parent flex/grid `gap-*`).
- **Touch targets and visual restraint.** Verify coarse-pointer targets reach 44x44 px via a shared height token, check dead responsive toggles (visible at `md` while controlling `lg`-only chrome), flag single-CTA rows and decorative card stripes, and verify 3-tier surface hierarchy (quiet settled items, loud exceptions).

## 5. Static sweep and raised-surface contrast math

Step 2 of the [source-sweep entry order](SKILL.md#audit-guides---read-the-file-that-matches-the-surface) (after quick web leads in [RECIPES §6](RECIPES.md#6-source-sweeps); for native apps use [MOBILE §7](MOBILE.md#7-source-sweeps-android-compose-and-ios-swiftui)). Run the bundled stdlib script against the web source root and token stylesheet (zero external dependencies):

```sh
python3 scripts/audit_web_source.py <path/to/src> \
  --tokens <path/to/tokens.css> \
  --base-selector '@theme static' \
  --light-selector ':root[data-theme="light"]'
```

Pass `--json` for machine-readable output. The script excludes `*.test.*`, `*.spec.*`, `*.stories.*`, `stories/`, `mocks/`, `gen/`, `__tests__/`, `dist/`, and `node_modules/`.

Manual follow-up `rg` leads when verifying hits:

```sh
rg -n 'md:overflow-hidden|overflow-hidden' src/components/layout src/routes
rg -n 'min-h-screen|100vh' src
rg -n 'role="tablist"|role="radiogroup"' src
rg -n 'beforeLoad|createLazyFileRoute|<Navigate' src/routes
```

Always confirm `overflow-hidden` against descendants using `sticky`, and confirm `outline-none` against whether the element relies on `box-shadow` rings (invisible in Forced Colors) or is an intentional programmatic focus target (`tabIndex={-1}`).

Verify every contrast pair in both dark and light themes (plus any custom palettes):

| Role pair | Minimum | Why |
| --- | --- | --- |
| Primary text on `bg`, `card`, `elevated` | 4.5:1 | Body readability (WCAG 1.4.3) |
| Muted / faint text on `bg`, `card`, `elevated` | 4.5:1 | Secondary metadata, placeholders, table labels |
| Accent text on `bg`, `card`, `accent-tint` | 4.5:1 | Links, active tabs, selected chips |
| `on-accent` on `accent` / `accent-solid` | 4.5:1 | Primary button text contrast |
| Status text (`danger`, `warning`, `success`, `info`) on matching `*-soft` tint | 4.5:1 | Status pills and inline alerts |
| `border-strong` / `control-border` on `bg`, `card`, `elevated`, `field` | 3.0:1 | Input/button boundaries on raised panels (WCAG 1.4.11) |
| Focus ring token on `bg`, `card`, `sidebar` | 3.0:1 | Keyboard focus indicator visibility (WCAG 1.4.11 / 2.4.7) |
| Sidebar label / foreground on `sidebar` and `sidebar-active` | 4.5:1 | Persistent navigation readability |

Also check:
- **Dark/light token parity:** every themed color role declared in the base block has a matching override in the alternate theme, with no legacy alias drift across sibling screens.
- **Typography, theme sync, and assets:** loaded font weights cover what utility classes request (no missing regular mono weight), HTML `<meta name="theme-color">` matches PWA manifest colors, and no dead boot-script flags remain.
- **Primitives and kit convergence:** count raw `<button>`, `<input>`, `<select>`, `<textarea>`, `<table>`, and `<dialog>` elements outside `components/ui/`, hardcoded colors, arbitrary pixel/rem brackets, `transition-all`, and local wrappers superseded by an updated shared UI package.

## 6. Source-first report template

Follow this structure (or merge into the full [SKILL.md §12](SKILL.md#12-report) table when combined with live browser captures):

```markdown
# Web UI/UX & Architecture Audit (<YYYY-MM-DD>)

**Verdict:** <two sentences: what is strong and the biggest risks>
**Skills applied:** <list>
**What works (preserve):** <2-4 concise bullets>
**Not checked:** <live browser screenshots, axe, screen reader, real-device touch, CWV>

## Static Sweep & Contrast Snapshot
<table of file count, sweep counts, and failing WCAG text/border pairs>

## High Impact / Quick Wins
### A. Functional, Auth, Data & Permission Bugs
### B. Layout, Navigation & IA Friction
### C. Accessibility, Keyboard & State Polish
### D. Styling, Contrast & Design System Hygiene

## Larger Refactors
### View Consolidation & Nested Per-Entry Pattern Matrix
| Current Views / Routes | Problem & Friction | Proposed Unified View + Nested Pattern |
| --- | --- | --- |

### Routing, State & Workflow Architecture
### UI Standardization & Kit Convergence

## Backlog Triage / Follow-ups
| Priority | ID / Area | Finding | Status (New / Tracked / Incomplete / Regressed) |
| --- | --- | --- | --- |
```

Cross-skill handoffs: live captures, axe, focus screenshots, offline reloads, and CWV stay in [SKILL.md](SKILL.md) / [RECIPES.md](RECIPES.md); framework conventions in [react-architect](../../frameworks/react-architect/SKILL.md) / [nextjs-architect](../../frameworks/nextjs-architect/SKILL.md); dead-code removal in [codebase-hygiene-reviewer](../codebase-hygiene-reviewer/SKILL.md); deep auth/XSS/CSP/CSRF in [security-reviewer](../security-reviewer/SKILL.md); monolith splits in [code-design-refactor](../../refactoring/code-design-refactor/SKILL.md).
