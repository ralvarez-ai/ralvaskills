# storybook-architect (digest)

Storybook 11 workbench: CSF3 stories, preview/decorators, play/a11y tests, visual regression, agent surface.

## Always-on rules
- Library Storybook per UI kit; app Storybook for multi-route apps. Proposals live here (delete losing ones once decided); permanent stories cover shipped components/states only.
- Storybook 11, Node 22.12+, TS 5.9/6.x (TS 7 drops Controls/args inference); upgrade with `npx storybook@latest upgrade`.
- One co-located `*.stories.tsx` per component (`src/stories/` for cross-feature flows/proposals, or level-mirrored in unified app workbenches). Sidebar `storySort`: Docs, Foundations, Primitives, Components, Features, Screens, Flows, Labs.
- CSF3 only (`satisfies Meta<typeof X>`, `satisfies StoryObj<typeof meta>`); `fn()` handlers; pure renders via real-provider decorators layered in `preview.tsx`/meta/story.
- Theme, palette, density, viewport are toolbar globals (`globals.viewport` for responsive stories; real `<iframe>`s for side-by-side `@media` Docs pages). Vitest only runs `initialGlobals`, so exercise dark/alternate themes via override stories (`globals`), Chromatic `modes`, or a matrix. Preview CSS must match production default tokens; redesign labs share one chrome kit; keep app and Storybook baselines separate.
- `play` tests: `within`, `userEvent`, `expect`, await async, one state per story. Static fixtures (frozen clock for relative time) + MSW; loading/empty/error/success are four stories.
- CI: `storybook build` on PRs, `test run --changed`, full run + `a11y.test = "error"` on `main`. Agent path: skills + CLI (`npx storybook tools test run --changed`); MCP only while dev server runs.

## Hard constraints
- Never disable a11y/snapshots to pass CI, commit `storybook-static/`, put Storybook in production deps, use `sleep`/`fireEvent` in `play`, or hit real APIs/clocks/randomness.

Full guide: invoke the storybook-architect skill.
