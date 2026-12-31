# Layout

How a screen is arranged: structure, spacing, grid, responsiveness and density. Part of [SKILL.md](SKILL.md); loaded when designing or reviewing a screen.

## 1. Start from the job, not the grid

- **One primary job per screen.** Name it in a sentence before drawing. Everything else is secondary and looks it.
- **Rank the content** (1, 2, 3) before placing it. Position, size and space follow the rank. Three things ranked first means nothing is.
- **Design with real content**: the longest name, zero items, one item, thousands, a missing image, a translated string 30 to 40% longer.

## 2. Page archetypes

Pick one and keep it for every screen of the same kind. A new archetype needs a reason.

| Archetype | Use for | Shape | Common failure |
|---|---|---|---|
| Overview / dashboard | state at a glance | summary first, then breakdowns, details on demand | a wall of equal cards with no order of reading |
| List / table | find and compare many | filters above, rows, bulk actions on selection | actions far from the rows they affect |
| List + detail | triage, inbox, assets | list pane plus detail pane; stacks on narrow screens | the selection is lost on back or reload |
| Detail / record | one object | identity and status header, sections, primary action by the title | every field at the same weight |
| Form / wizard | create or change | one column, grouped, actions at the end | multi-column forms that break reading order |
| Editor / canvas | make something | canvas takes the space; tools at the edges; panels collapse | chrome larger than the work |
| Marketing / content | persuade, explain | one idea per band, one call to action per view | competing buttons, text over busy images |

## 3. The app shell

- **Stable frame**: header, navigation and content region keep their place across routes. Only content changes.
- **One page title, once.** When a persistent shell header owns the page title, do not repeat an `<h1>` in the view body.
- **Avoid stacked dividers.** Don't layer redundant borders across the top bar, tabs and toolbar; keep one clear separator per navigation band.
- **One scroll container per axis.** Nested scrolling traps the wheel and the thumb. A table may scroll horizontally inside the page; a page scrolling inside a page is a bug.
- **Avoid double chrome on card tables.** When a table sits inside a card, avoid double borders or redundant outer padding; keep inline padding on toolbars and pagination footers.
- **Contain `sr-only` table captions.** Give horizontal table scroll wrappers `relative overflow-x-auto` so visually hidden captions and off-screen controls do not leak horizontal overflow on 320 to 390 px viewports.
- **Sticky sparingly**: header, table head, form action bar. Sticky elements together stay under about a quarter of a short viewport, and never cover the focused element (`scroll-padding-top`, WCAG 2.4.11).
- **Full height with dynamic units**: `min-height: 100dvh`, not `100vh`, so mobile browser bars do not cut content. Add `env(safe-area-inset-*)` for fixed bars (needs `viewport-fit=cover`).

## 4. Grid and alignment

- **Few alignment lines.** Edges of headings, fields and cards share them. A stray 4 px offset reads as a mistake.
- **CSS Grid for two dimensions, Flexbox for one.** `grid-template-columns: repeat(auto-fit, minmax(min(18rem, 100%), 1fr))` covers most card grids without breakpoints.
- **`min-width: 0`** on flex and grid children that hold long text, or they force overflow.
- **Max width by content**: prose 45 to 75 characters (`max-width: 65ch`); forms about 32 to 40rem; data tables and canvases use the width.
- **Center the column, left-align the text.** Centered body text beyond two or three lines is hard to read.
- **Numbers right-aligned** in tables with `tabular-nums`; text left-aligned; headers align with their column.

## 5. Spacing

- **One scale** (4 px base: 4, 8, 12, 16, 24, 32, 48, 64). No one-off values.
- **Proximity means relation.** Space inside a group is smaller than space between groups, usually by at least 1.5 times. A label sits closer to its own field than to the field above.
- **Space before lines before boxes.** Group with space first, add a divider if that fails, a card only when the content is a separate object. Cards inside cards almost never help.
- **Let the parent own the gap** (`gap`), not each child's margin. Avoid `space-y-*` where children may carry `m-0` (margin resets silently collapse the gap); prefer flex or grid `gap-*`.
- **Single owner of list-row padding.** When a list container swaps a table for row items on narrow screens, let either the list wrapper or the row component own the horizontal and vertical padding, never both.
- **Concentric radii**: outer radius = inner radius + padding.

## 6. Responsive

- **Content decides where a layout changes**, using the project's breakpoint steps (do not invent per-screen ones).
- **Container queries** (`@container`) when a component's shape depends on its container, not the viewport.
- **Fluid type** with `clamp()` that still follows user zoom (include a `rem` term).
- **Check at least** 320, 375, 768, 1280 and 1920 px wide, plus a short landscape phone. At 320 px there is no horizontal scroll except for data tables and canvases (WCAG 1.4.10).
- **Zoom to 200%** and apply wider text spacing: nothing clips or overlaps. Heights of text containers are minimums, not fixed.
- **Reflow, do not shrink.** Columns stack, side panels become sheets, toolbars collapse into a menu, tables become rows of label and value or scroll with a pinned first column. Wide tables declare an explicit mobile layout (stacked/summary rows below the breakpoint, or a deliberate justification for horizontal scroll) instead of letting per-column `min-width` silently push columns off-screen.
- **Don't spend a full row on one phone toggle.** On narrow viewports, fold solitary chart or list controls (e.g. lock, reset, legend toggle) into an existing header/footer row or corner slot rather than reserving a mostly empty 44 px+ band above the content.
- **Do not hide capability on small screens** without another path to it.
- **Pointer, not width, sets target size**: `@media (pointer: coarse)` for 44 px targets.
- **Reading order in the DOM matches the visual order.** `order` and absolute placement do not fix a wrong document.

## 7. Density

- **Match the use**: expert tools used all day are denser; occasional and public screens breathe. Pick one per product, or offer a compact mode as a token set, not per screen.
- **Dense is not crowded**: keep alignment, grouping and 24 px minimum targets (WCAG 2.5.8).
- **Show the data, not the chrome.** If borders, icons and labels outweigh the values, remove some.

## 8. Layout stability

- **Reserve space** for images (`width`/`height` or `aspect-ratio`), embeds, ads and async blocks.
- **Skeletons match the final shape**, so nothing jumps when data lands.
- **Insert nothing above what the user is reading or about to click.** New items announce themselves ("3 new") and load on request.
- **`scrollbar-gutter: stable`** where content height changes would shift the page sideways.

## Review checks

| Check | How |
|---|---|
| Primary job and action are obvious in 5 seconds | screenshot, blur or squint at it |
| No horizontal page scroll at 320 px | resize; `document.documentElement.scrollWidth > innerWidth` |
| Long, empty and huge data hold up | seed or intercept responses |
| One scroll container per axis | scroll every region by wheel and touch |
| Same kind of screen, same archetype | screenshot sibling routes side by side |
| Spacing comes from the scale | grep arbitrary values (`-\[\d+px\]`) |
| Nothing jumps on load | throttle the network and watch; measure CLS |

## 9. Density and attention queue (December 2026)

- **Keep one compact command bar** (search + filter trigger + view switch) with active removable chips only when filters are set; do not stack a second filter row or a standalone CTA row.
- **Pin actionable exceptions above the fold** on both desktop and phone (Overdue, over-budget, out of stock, blocked sync). Recessed muted surfaces hold passive context; urgent items belong at the top.
- **In admin/operator tables mask operator identity by default** and collapse repeated self references to `You`.
- **Verify the style layer hierarchy on the real viewport**: a tab strip that overflows or a fixed `w-40` date input clips its placeholder; measure `scrollWidth > clientWidth`, not only a screenshot glance.
