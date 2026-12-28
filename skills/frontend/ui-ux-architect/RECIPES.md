# UI/UX - Reference Implementations

Component recipes and token templates referenced by [SKILL.md](SKILL.md). Loaded on demand.

## 1. Radix + shadcn dialog wrapper

```tsx
// components/ui/dialog.tsx - shadcn/ui-style Radix wrapper (unified `radix-ui` package)
"use client";
import type { ComponentProps } from "react";
import { X } from "lucide-react";
import { Dialog as DialogPrimitive } from "radix-ui";
import { cn } from "@/lib/utils";

export const Dialog = DialogPrimitive.Root;
export const DialogTrigger = DialogPrimitive.Trigger;
export const DialogTitle = DialogPrimitive.Title;
export const DialogDescription = DialogPrimitive.Description;
export const DialogClose = DialogPrimitive.Close;

export function DialogContent({
  className,
  children,
  ...props
}: ComponentProps<typeof DialogPrimitive.Content>) {
  return (
    <DialogPrimitive.Portal>
      {/* `animate-in` / `fade-in-0` come from `tw-animate-css` (not Tailwind 4 core). */}
      <DialogPrimitive.Overlay className="fixed inset-0 bg-black/50 motion-safe:data-[state=open]:animate-in motion-safe:data-[state=open]:fade-in-0" />
      <DialogPrimitive.Content
        className={cn(
          "fixed left-1/2 top-1/2 z-50 grid w-full max-w-lg -translate-x-1/2 -translate-y-1/2",
          "gap-4 border bg-background p-6 shadow-lg",
          // Use `outline-hidden` (not `outline-none`) so `forced-colors: active` preserves focus.
          "focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring",
          className,
        )}
        {...props}
      >
        {children}
        {/* Always include a visible close control for touch/pointer users without Escape. */}
        <DialogPrimitive.Close
          aria-label="Close"
          className="absolute right-2 top-2 inline-flex min-h-11 min-w-11 items-center justify-center rounded-sm focus-visible:outline-hidden focus-visible:ring-2 focus-visible:ring-ring"
        >
          <X className="size-4" aria-hidden="true" />
        </DialogPrimitive.Close>
      </DialogPrimitive.Content>
    </DialogPrimitive.Portal>
  );
}
```

- Always render `<DialogTitle>` (use `className="sr-only"` only when no visible title is desired) and `<DialogDescription>` (or `aria-describedby={undefined}`) to satisfy Radix and assistive-tech labeling.
- Components live in your repo, not as a dep - you own and adapt them.
- Never style by overriding library internals. If Radix doesn't expose the part you need, file an issue / find another primitive.

## 2. Tailwind 4 `@theme inline` design tokens

```css
/* app/globals.css - Tailwind 4 with native CSS variables */
@import "tailwindcss";
@import "tw-animate-css";

/* Enable manual dark mode toggle (`.dark` class); swap selector for `[data-theme="dark"]`. */
@custom-variant dark (&:where(.dark, .dark *));

/* Define mutable semantic values on :root so scoped overrides re-resolve cleanly. */
:root {
  /* Colors - semantic naming, OKLCH for perceptually uniform palettes */
  --background: oklch(1 0 0);
  --foreground: oklch(0.15 0 0);
  --primary: oklch(0.55 0.18 250);
  --primary-foreground: oklch(1 0 0);
  --muted: oklch(0.96 0 0);
  --muted-foreground: oklch(0.45 0 0);
  --destructive: oklch(0.6 0.21 25);
  --border: oklch(0.92 0 0);
  --ring: var(--primary);
}

@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --background: oklch(0.13 0 0);
    --foreground: oklch(0.97 0 0);
    /* ... dark mode overrides ... */
  }
}

.dark,
[data-theme="dark"] {
  --background: oklch(0.13 0 0);
  --foreground: oklch(0.97 0 0);
  /* ... dark mode overrides ... */
}

/* `@theme inline` keeps var(...) refs live for scoped/manual dark overrides (not frozen on :root). */
@theme inline {
  --color-background: var(--background);
  --color-foreground: var(--foreground);
  --color-primary: var(--primary);
  --color-primary-foreground: var(--primary-foreground);
  --color-muted: var(--muted);
  --color-muted-foreground: var(--muted-foreground);
  --color-destructive: var(--destructive);
  --color-border: var(--border);
  --color-ring: var(--ring);

  /* Radii */
  --radius-sm: 0.25rem;
  --radius-md: 0.375rem;
  --radius-lg: 0.5rem;

  /* Spacing multiplier - 4px base (generates --spacing-1 = 0.25rem, --spacing-2 = 0.5rem, etc.). */
  /* Add `--spacing-*: initial;` above if restricting to an explicit allowlist of steps. */
  --spacing: 0.25rem;
}
```

- **Semantic over literal names.** `--color-primary` not `--color-blue-500`.
- **OKLCH** - perceptually uniform, future-proof, wider gamut. `oklch(L C H)`.
- **Spacing on a 4 px base.** Don't introduce one-off values.
- **Type scale** centralized too (`--text-sm`, `--text-base`, etc.).

## 3. Required UI states - shape contract

Every async surface needs **loading / error / empty / success**. Concrete shapes:

### Loading
- Skeletons for content areas; spinners for button-level "working".
- `aria-busy="true"` on the loading region.
- Suppress loading flash for fetches < 300 ms.

### Error
- Plain language: "We couldn't load your orders." Not "Error 503".
- Retry button (most errors are transient).
- Correlation ID visible for support: "If this keeps happening, reference `req_01J9…`".
- No stack traces in the UI - log server-side, show the ID.
- Differentiate: network → retry, auth → redirect to login, validation → highlight field.

### Empty
- First-time empty: "You haven't created any orders yet. [Create your first.]"
- Filtered empty: "No orders match the current filters. [Clear filters.]"
- Action always present.
- Illustration optional; subtle.

### Success / data
- Tabular data uses `<table>` with `<th scope="col">`, `<caption>`.
- Pagination matches [rest-api-architect §5](../../protocols/rest-api-architect/SKILL.md#5-pagination---cursor-not-offset) cursors - "Load more" or intersection-observer infinite scroll.
- Refetch indicator near the title; no full-screen overlay.

## 4. Design system maturity ladder

| Level | What | Tooling |
|---|---|---|
| 0 - Ad hoc | Tailwind utilities everywhere, no shared components | Tailwind alone |
| 1 - Primitives | Shared `Button`, `Input`, `Card`, `Dialog` in `components/ui/` (shadcn-style) | + Radix + shadcn recipes |
| 2 - Tokens | Design tokens centralized, dark mode, semantic colors | + design tokens in `@theme` |
| 3 - Patterns | Composed `<UserCard>`, `<OrderList>` published as feature components | (no new tooling - convention) |
| 4 - Documented system | Storybook / native catalog published, visual regression tests | + Storybook (web) or `:catalog` + Roborazzi (Android) |

- **Start at Level 1** for any non-throwaway project - refactoring up later costs more.
- **Climb to Level 2** when >1 developer is touching styles - tokens prevent visual drift.
- **Level 4 splits into two tiers:**
  - **Library Storybook / `:catalog`:** standard for every shared UI library (all primitives, variants, states and a11y). On web: `apps/storybook/` or `demo/.storybook/`; on Android/Compose: a non-published `:catalog` module + `@Preview` multipreviews + Roborazzi.
  - **App Storybook / `:catalog`:** recommended for any multi-route product app to unify kit primitives, domain components, required states and live layout/shell/style comparisons via toolbar globals (theme, style layer, palette, density, viewport) instead of parallel HTML mockups. On Vite apps with `vite-plugin-pwa`, strip the PWA plugin in `viteFinal`; keep experimental style layers in `.storybook/preview.css` so app styles stay untouched until decided. On Compose (especially AGP 9 / Kotlin 2.5), prefer a plain debug-only `:catalog` module + `@Preview` + Roborazzi over KSP-based browsers that lag behind new toolchains.
- **Anti-clutter rule:** keep permanent stories/catalog screens for real components and states; delete losing proposal stories/screens once a decision lands (Git keeps history). See `mockup-architect`.

## 5. Accessibility testing setup

```ts
// vitest.setup.ts - axe in component renders (structural/ARIA checks in jsdom only)
import { expect } from "vitest";
import * as matchers from "vitest-axe/matchers";
expect.extend(matchers);
```

```ts
// any.test.tsx
import { render } from "@testing-library/react";
import { axe } from "vitest-axe";

it("has no a11y violations", async () => {
  const { container } = render(<MyComponent />);
  expect(await axe(container)).toHaveNoViolations();
});
```

`happy-dom` breaks axe, and `jsdom` skips layout/paint rules (`color-contrast`, `target-size`). Run full rendered checks in Playwright below or Vitest Browser Mode.

Playwright e2e:

```ts
import AxeBuilder from "@axe-core/playwright";
test("home page has no a11y violations", async ({ page }) => {
  await page.goto("/");
  // Explicitly request WCAG 2.2 tags: target-size (2.5.8) is disabled by default in axe-core.
  const results = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22a", "wcag22aa"])
    .analyze();
  expect(results.violations).toEqual([]);
});
```

Lighthouse a11y score ≥ 95 where CI already runs Lighthouse. Its accessibility audits are a subset of axe, so it never replaces axe.
