# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

| Dependency | Version | Purpose |
|---|---|---|
| storybook | 11.x | Story workbench, docs, test runner integration |
| @storybook/react-vite | 11.x | React framework with the Vite builder |
| @storybook/addon-a11y | 11.x | axe accessibility checks per story |
| @storybook/addon-vitest | 11.x | Runs stories as Vitest tests, including `play` |
| @storybook/addon-mcp | 11.x | Optional MCP tools at `/mcp` while the dev server runs |
| @storybook/test | 11.x | `expect`, `fn`, `within`, `userEvent` (re-exported by `storybook/test`) |
| msw | 2.x | Network fixtures for stories that fetch |
| msw-storybook-addon | 3.x | MSW initialization in the preview |
| chromatic | latest | Hosted visual regression on stories |

## Notes

- **Storybook 11 requires Node 22.12+** and TypeScript 5.9 or 6.x when the project is typed.
- **Vitest** is the test runner behind the Vitest addon; see [react-architect](../../frameworks/react-architect/STACK.md) and [typescript-architect](../../languages/typescript-architect/STACK.md) for the test stack.
- **Chromatic is optional**: Playwright screenshots or another image-diff service substitute for it when the project already has Playwright.
- **Compose kits** (`@storybook/addon-a11y` for Compose) are the Android analogue documented in [android-architect](../../frameworks/android-architect/SKILL.md), which prefers `:catalog` + `@Preview` + Roborazzi.

_Last reviewed: 2026-12-22_
_Skill version at last review: 0.2.0_
