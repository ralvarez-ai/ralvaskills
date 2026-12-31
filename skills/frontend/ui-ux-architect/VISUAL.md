# Visual design

Hierarchy, type, color, depth, icons, imagery and consistency. Part of [SKILL.md](SKILL.md); token mechanics are in §3 there.

## 1. Direction before decoration

- **State the character in three words** (for example calm, precise, dense) and the audience. Every choice below answers to it.
- **An existing brand or design system wins.** Extend it; do not restyle it in passing.
- **One memorable device** per product (a type treatment, a color move, a layout signature). The rest stays quiet.
- **Avoid the stock-kit look**: default radius, default shadow, default accent and a centered hero with three cards. If the screen could belong to any product, it is not designed yet.
- **Zero radius everywhere is as much a stock default as one radius on everything.** Use a shape hierarchy by surface size and role, and match platform surface shapes on native targets.

## 2. Hierarchy

- **Contrast creates order**: size, weight, color, space. Use two at once for the top level, not all four everywhere.
- **Three levels of text** carry most screens: primary, secondary, tertiary. More levels stop being distinguishable.
- **One primary action per view.** Secondary actions are outlined or quiet; destructive actions are not styled as the primary unless they are the point of the dialog.
- **De-emphasize instead of enlarging.** Making the rest quieter works better than making one thing louder.

## 3. Typography

- **One or two families.** A second one has a job (display, or monospace for ids and code).
- **A scale, not free sizes**: 5 to 7 steps. Body at 16 px for reading surfaces; 14 px is acceptable in dense tools; inputs at 16 px on mobile so iOS does not zoom.
- **Line height** about 1.5 for body, 1.1 to 1.3 for headings. Tighter tracking on large display text, wider on all-caps labels.
- **Weights with meaning**: regular, medium, semibold. Avoid thin weights for UI text.
- **`text-wrap: balance`** for headings, `pretty` for paragraphs (progressive enhancement).
- **`tabular-nums`** wherever digits change or line up.
- **Load fonts without a jump**: self-hosted, subset, `font-display: swap` with a metric-matched fallback, preload only the face used above the fold.

## 4. Color

- **Roles, not swatches**: background, surface, text, muted text, border, accent, focus, and status (success, warning, danger, info). Components never name a hue.
- **Neutrals do most of the work.** The accent marks action and selection; if everything is accented, nothing is.
- **Color is never the only signal** (WCAG 1.4.1): pair with text, icon or shape.
- **Emphasize exceptions over defaults.** Keep routine settled statuses visually quiet and reserve strong emphasis for states that need attention or action.
- **Dark mode is designed, not inverted**: elevation gets lighter surfaces, saturated colors are toned down, pure black and pure white are rare, shadows matter less than borders.
- **Check every pair** in every theme, including disabled-looking text that is still meant to be read, placeholder, and text on accent fills.

## 5. Depth and surfaces

- **A small elevation ladder**: flat, raised, floating, overlay. Each has one shadow token.
- **Layered soft shadows** (a hairline plus two broader soft ones) read better than one heavy blur.
- **Border or shadow, with a reason**; both at full strength is noise.
- **One surface grammar per theme.** Do not split sibling routes between an open transparent canvas and boxed card containers inside the same theme; pick one primary container model and apply it consistently.
- **Overlays say what is behind them**: scrim for modal, none for a popover.

## 6. Icons and imagery

- **One icon set**, one stroke weight, sizes from the type scale. Icons support words; icon-only is for universally known actions, with a name and a tooltip.
- **Optical alignment over mathematical**: play triangles and chevrons need a nudge.
- **Images have a purpose.** Real product captures beat stock and generated filler. Fixed aspect ratios, a defined fallback, `alt` that says what matters or `alt=""`.
- **Text over images** needs a scrim and a checked contrast at every crop.

## 7. Interaction states

Every interactive element defines: rest, hover, active (pressed), focus-visible, disabled, and where relevant selected, loading and invalid. One hover treatment and one focus ring across the product. Hover never carries information that touch users need.

## 8. Writing in the interface

- **Words of the user**, not of the database or protocol.
- **Buttons say the action** ("Delete project"), not "OK" or "Submit".
- **Sentence case**, one term per concept, no filler ("Please", "successfully").
- **Errors say what happened and what to do.** Dates, numbers and units are formatted by locale.

## Review checks

| Check | How |
|---|---|
| Reading order matches the ranking | squint test on a screenshot |
| One primary action per view | count filled buttons |
| Type sizes and spacing come from the scale | collect computed `font-size` values on the page; more than about 8 is drift |
| No hand-written colors | grep `#[0-9a-fA-F]{3,8}`, `rgb(`, palette classes |
| All themes pass contrast | axe in each theme, plus manual on images and gradients |
| Same element looks the same everywhere | screenshot the buttons, inputs and cards of five routes together |
| All states exist | tab through, hover, press, disable, load |

## 9. Operator console restraint and PII (December 2026)

- **Mask PII by default in operator consoles and audit logs**: render emails as `o•••••@domain` (first character plus domain), names as initials or first name, with per-cell Reveal and Copy controls and `You` for the signed-in actor. Never expose raw addresses in table columns, filters, screenshots or audit details unless explicitly approved.
- **No decorative colored top stripes on cards.** Color belongs on deltas, status and exceptions, not as ornament on neutral cards.
- **No full-width row or card spent on a single button.** Lift the primary CTA into the page header and keep the workspace row for content.
- **Keep neutral financial totals neutral ink.** Reserve semantic green/red/amber for deltas, warnings and exceptions; bright semantic colors on Net Worth, Cash or Investments reduce trust and hierarchy.
- **Quiet settled states, loud exceptions**: a `Confirmed` state can be plain muted text; only `Draft`, `Overdue`, `Offline` and `Error` earn badge weight.
