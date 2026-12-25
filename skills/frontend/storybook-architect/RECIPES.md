# Recipes

Full working configs for Storybook 11. Treat them as baselines: `npx storybook init` generates the real files, and these show the shape and the decisions.

## Recommended file trees

### Component library

```
ui-kit/
├─ .storybook/
│  ├─ main.ts
│  ├─ preview.tsx
│  └─ vitest.setup.ts
├─ public/mockServiceWorker.js
└─ src/
   ├─ components/
   │  └─ Button/
   │     ├─ Button.tsx
   │     ├─ Button.stories.tsx
   │     ├─ Button.test.tsx
   │     └─ index.ts
   ├─ foundations/
   │  ├─ Tokens.stories.tsx
   │  └─ Typography.stories.tsx
   ├─ docs/
   │  ├─ Introduction.mdx
   │  └─ Accessibility.mdx
   ├─ decorators/
   │  ├─ withTheme.tsx
   │  └─ withRouter.tsx
   └─ test/
      ├─ fixtures/
      └─ msw/handlers.ts
```

### App

```
web/
├─ .storybook/
│  ├─ main.ts
│  ├─ preview.tsx
│  └─ vitest.setup.ts
├─ public/mockServiceWorker.js
└─ src/
   ├─ features/
   │  └─ billing/
   │     ├─ InvoiceList.tsx
   │     ├─ InvoiceList.stories.tsx
   │     └─ InvoiceList.test.tsx
   ├─ stories/                  # cross-feature only
   │  ├─ pages/AppShell.stories.tsx
   │  ├─ flows/Checkout.stories.tsx
   │  ├─ labs/Redesign.stories.tsx
   │  ├─ decorators.tsx
   │  └─ docs/GettingStarted.mdx
   ├─ test/
   │  ├─ fixtures/
   │  └─ msw/handlers.ts
   └─ styles/tokens.css
```

Rules that keep the trees honest:

- `.storybook/` holds configuration only; never nest stories there.
- A story file sits in the same folder as the component it documents, or under `src/stories/` when it composes several features.
- `src/stories/` is not a second `components/` folder: if a story belongs to one feature, move it back.
- Fixtures and handlers are shared with the test suite, not duplicated for stories.
- Decorators live in one place (`src/decorators/` or `src/stories/decorators.tsx`), not copy-pasted per story.
- MDX docs live under a `docs/` folder; assets stay small, local and referenced by relative path.

### Sidebar

The title path is the sidebar, so the tree above already encodes most of the order. Pin it in `preview.tsx` so a new file cannot reshuffle the list:

```ts
parameters: {
  options: {
    storySort: {
      order: ["Docs", "Foundations", "Primitives", "Components", "Features", "Screens", "Flows", "Labs"],
    },
  },
},
```

`Docs/` first (introduction, tokens, accessibility, contribution), product levels in the middle, `Labs/` last and pruned. Nest by feature, not by file: `Features/Billing/InvoiceList`, not `Features/InvoiceList`. Proposal stories live in `Labs/` and are deleted once the direction is decided.

## `.storybook/main.ts`

```ts
import type { StorybookConfig } from "@storybook/react-vite";

const config: StorybookConfig = {
  stories: ["../src/**/*.mdx", "../src/**/*.stories.@(ts|tsx)"],
  addons: ["@storybook/addon-docs", "@storybook/addon-a11y", "@storybook/addon-vitest", "@storybook/addon-mcp"],
  framework: { name: "@storybook/react-vite", options: {} },
  staticDirs: ["../public"],
};

export default config;
```

Keep only discovery, addons, framework and `staticDirs` here (`staticDirs` serves `public/mockServiceWorker.js` for MSW). Autodocs is tag-driven (`tags: ["autodocs"]` in `preview.tsx` or story meta via `@storybook/addon-docs`); `docs.autodocs` was removed in Storybook 9+. Builders, aliases and plugins belong to the app's Vite config, which Storybook merges.

## `.storybook/preview.tsx` with toolbar globals

```tsx
import type { Preview } from "@storybook/react-vite";
import "../src/styles/tokens.css";

const preview: Preview = {
  parameters: {
    controls: { matchers: { color: /(background|color)$/i, date: /Date$/i } },
    a11y: { test: "error" },
  },
  globalTypes: {
    theme: {
      description: "Color theme",
      toolbar: { icon: "mirror", items: ["light", "dark"], dynamicTitle: true },
    },
  },
  initialGlobals: { theme: "light" },
  decorators: [
    (Story, { globals }) => (
      <div data-theme={globals.theme}>
        <Story />
      </div>
    ),
  ],
};

export default preview;
```

One global per axis the owner can choose (theme, palette, density). Viewport is the built-in addon: declare sizes under `parameters.viewport` instead of a custom global. Vitest `test run` only executes stories under `initialGlobals`; cover non-default modes with explicit override stories (for example `export const Dark: Story = { globals: { theme: "dark" } }`), Chromatic `modes`, or a Vitest global matrix so dark and alternate palettes cannot regress silently.

## A typed story with a play function

```tsx
import type { Meta, StoryObj } from "@storybook/react-vite";
import { expect, fn, userEvent, within } from "storybook/test";
import { LoginForm } from "./LoginForm";

const meta = {
  component: LoginForm,
  title: "Features/Auth/LoginForm",
  args: { onSubmit: fn() },
  tags: ["autodocs"],
} satisfies Meta<typeof LoginForm>;

export default meta;
type Story = StoryObj<typeof meta>;

export const InvalidEmail: Story = {
  play: async ({ canvasElement, args }) => {
    const canvas = within(canvasElement);
    await userEvent.type(canvas.getByLabelText("Email"), "not-an-email");
    await userEvent.click(canvas.getByRole("button", { name: "Sign in" }));
    await expect(canvas.findByText("Enter a valid email")).resolves.toBeVisible();
    expect(args.onSubmit).not.toHaveBeenCalled();
  },
};
```

## MSW in the preview

```ts
import { initialize, mswLoader } from "msw-storybook-addon";
import { handlers } from "../src/test/msw/handlers";

initialize();

const preview: Preview = {
  loaders: [mswLoader],
  parameters: { msw: { handlers } },
};
```

Initialize the worker script once (`npx msw init public/`), keep `staticDirs: ["../public"]` in `.storybook/main.ts` so `mockServiceWorker.js` is served, and call `initialize()` before exporting `preview` (pass `{ onUnhandledRequest: "bypass" }` if non-mocked local assets are loaded). Never point handlers at a real API. Per-story overrides go in `parameters.msw.handlers`, and the loader resets between stories.

## Vitest projection for story tests

`.storybook/vitest.setup.ts`:

```ts
import * as a11yAddonAnnotations from "@storybook/addon-a11y/preview";
import { setProjectAnnotations } from "@storybook/react-vite";
import { beforeAll } from "vitest";
import * as projectAnnotations from "./preview";

const project = setProjectAnnotations([a11yAddonAnnotations, projectAnnotations]);

beforeAll(project.beforeAll);
```

`vitest.config.ts`:

```ts
import { storybookTest } from "@storybook/addon-vitest/vitest-plugin";
import { playwright } from "@vitest/browser-playwright";
import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    projects: [{
      plugins: [storybookTest({ configDir: ".storybook" })],
      test: {
        name: "storybook",
        setupFiles: [".storybook/vitest.setup.ts"],
        browser: { enabled: true, headless: true, provider: playwright(), instances: [{ browser: "chromium" }] },
      },
    }],
  },
});
```

Then `npx storybook tools test run --changed` runs only the stories touched by the diff.

## CI gate (GitHub Actions)

```yaml
- run: pnpm exec storybook build --quiet
- run: pnpm exec storybook tools test run --changed --ci
```

Add the full run (no `--changed`) plus the a11y job on `main`. Upload the built static site only if the team wants a hosted preview, and make that artifact internal.
