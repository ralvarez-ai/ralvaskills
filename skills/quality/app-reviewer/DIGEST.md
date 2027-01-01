# app-reviewer digest

End-to-end live and source-first audit of websites, web apps, and native mobile apps (Android Compose and iOS SwiftUI): captures, flows, consolidation, UX/ergonomics, accessibility, performance, security surface, and design-system parity.

## Always-on rules

- Propose, never edit; back every finding with `file:line` and screenshot/baseline evidence (browser for web rendering, Roborazzi/emulator/device for native).
- Judge against the product's own design system first; check the project's backlog to separate net-new findings from tracked work, name what works well, and state what was not checked (incl. hardware-only mobile checks).
- Wait past transitions and retries before reading live state; deliberate behavior is not a bug.
- Web live + source (`RECIPES.md`, `WEB_UI.md`): sweep 320, 390, 768, and 1440 px; check view consolidation (drawers, expandable rows, split panes), CSS cascade traps (`overflow-hidden` breaking `sticky`, `100vh` vs `100dvh`, `outline-none` vs `outline-hidden`, `space-y-*` collapse), `scripts/audit_web_source.py` raised-surface contrast (>= 4.5:1 text, >= 3:1 UI borders), simultaneous `503` outage handling, Storybook/app token parity, and offline reloads.
- Native mobile (`MOBILE.md`): audit screen consolidation (mostly-empty routes, duplicated hubs, dead tabs still fetching, writes trapped in secondary screens -> sheets, expandable rows, swipe, overflow, sub-tabs), 48dp/44pt targets (incl. widgets), thumb reach, optimistic-write data-loss/race bugs, snackbar dock traps, `ImeAction`/`imePadding`/rotation persistence (no plaintext passwords in `rememberSaveable`), stale-data errors, filtered-empty pagination traps, offline guards, edge-to-edge `contentPadding` (excluding IME from rails/drawers), pane-width breakpoints post-drawer, 200% font scale / Dynamic Type, TalkBack/VoiceOver, and system-bar/light/dark contrast parity.
- Group refactoring audits into High Impact / Quick Wins vs Larger Refactors with a consolidation matrix.

## Hard constraints

- Never submit, delete, pay, or send on production during a review.
- Never report performance numbers from a development server.

Full guide: invoke the app-reviewer skill.
