# ide-ui-designer (digest)

Accessible, responsive, high-density browser IDE and code-editor UI craft.

## Always-on rules
- Engine: CodeMirror 6 (small bundle, touch, custom grammars, CSS var theming) or Monaco (VS Code language services, desktop-first); never hand-roll `<textarea>`/`contentEditable` editors; lazy-load editor chunks.
- Topology: Activity Rail, resizable Explorer, Editor/Split, Problems/Output tray, optional Assistant pane, monospace Status Bar. `ResizeObserver` sizing, persisted ratios, single scroll container per axis, phone bottom bar + card lists.
- Safety signaling: separate mutable drafts, live read-only targets, and immutable snapshots with mode rails, underlines, banners, and explorer markers (`A`, `M`, `REF`, `FAIL`).
- Focus: `Tab` escape hatch (`Esc` / `Ctrl+M`) announced via `aria-live="polite"`; command palette (`Cmd/Ctrl+K` or `F1`); modals set `inert` on app shell and restore focus on `Escape`.
- Concurrency: `ETag`/`If-Match` saves (`412` opens merge view, never overwrites); lock buffers read-only during active agent writes; inline diffs with Accept/Revert + `Alt+F5` jump; clickable `file:line:col` diagnostics.
- Tokens: semantic CSS vars for all syntax/gutter/diff roles, `>= 4.5:1` over tinted surfaces, `@media (forced-colors: active)` fallbacks, `tabular-nums`, verified to 200% zoom.

## Hard constraints
- Never ship an editor that traps `Tab` with no escape hatch, silently overwrites on `412`, or hardcodes syntax colors outside CSS variables.

Full guide: invoke the ide-ui-designer skill.
