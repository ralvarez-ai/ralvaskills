# storybook-architect (digest)

Operator's summary of Storybook 11 conventions: stories as the UI workbench, the preview layer, interaction and a11y tests, visual regression, and the agent surface.

## Always-on rules

- A Library Storybook per shared UI kit; an app Storybook for multi-route apps. Once adopted, new UI proposals go there instead of `mockups/`, and losing proposals are deleted after the decision.
- Permanent stories cover shipped components and required states only. Storybook is dev tooling: it never enters the production bundle, and built output is never committed.
- Storybook 11, Node 22.12+, TypeScript 5.9 or 6.x (TS 7 drops Controls/args inference without the TS 6 compiler API). Upgrade with `npx storybook@latest upgrade`; never hand-edit generated addon entries.
- One story file per component, co-located (`Button.stories.tsx` beside `Button.tsx`). A library keeps stories beside components; an app keeps them beside features and reserves `src/stories/` for cross-feature pages, flows and proposals.
- Sidebar order by level, pinned with `storySort`: Docs, Foundations, Primitives, Components, Features, Screens, Flows, Labs. Group by feature name, never a flat component list; `Labs/` proposals are deleted once decided.
- CSF3 only: meta as the default export, stories as objects, `satisfies Meta<typeof X>` and `satisfies StoryObj<typeof meta>`. No template functions.
- Args are the controls; configure `argTypes` only where inference is wrong. Use `fn()` for handlers, spread defaults from another story.
- A story's render is pure: no store reads, network calls or route parsing. Provide those through decorators.
- Decorators layer and add only what the lower layer lacks: providers in `preview.ts`, feature context in a meta, one-off wrappers in a story. Use the real providers.
- Theme, palette, density and viewport are toolbar globals, not one story per combination; responsive stories switch `globals.viewport` without fake width boxes or extra chrome, and side-by-side breakpoint Docs pages use real `<iframe>`s so `@media` queries fire. Preview CSS must never define the sole copy of the default token layer separately from production root attributes.
- Multi-view redesign labs share one shell/card/icon kit. Keep app-route and Storybook visual baselines separate.
- `play` functions for behavior: `within`, `userEvent`, `expect`, no sleeps, await async state, one behavior per story, named for the state reached.
- Static fixtures for presentation (freeze the wall clock for relative-time stories); MSW for fetching. Loading, empty, error and success are four stories, not knobs. Never production APIs or secrets.
- The a11y addon must be clean; set `a11y.test = "error"` in CI and check contrast per theme variant.
- Visual regression only on deterministic stories; disabling a snapshot needs a reason, and accepting a diff is a decision.
- CI: `storybook build` on every PR, `test run --changed` for the fast gate, full run plus a11y on `main`. Never publish static Storybook without review.
- Agent surface: skills plus the headless CLI by default (`.claude/skills/` or `.agents/skills/`, a `## Storybook` section in `AGENTS.md`); the MCP addon at `http://localhost:6006/mcp` only while the dev server runs. Verify with `npx storybook tools test run --changed`.

## Hard constraints

- Never disable a11y checks or snapshots to make CI green.
- Never commit `storybook-static/` or built output.
- Never put Storybook packages in production dependencies.
- Never use `sleep`, fixed timeouts or `fireEvent` in a play function.
- Never let a story hit a real backend, real clock or real randomness.

Full guide: invoke the storybook-architect skill.
