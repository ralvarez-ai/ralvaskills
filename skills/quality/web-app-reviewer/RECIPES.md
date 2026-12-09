# Web App Reviewer - Recipes

Report format and measurement snippets for [SKILL.md](SKILL.md). Loaded on demand.

## 1. Report format

```markdown
# Review: <product> - <date>

**Verdict:** <two sentences: state of the product and the biggest problem>
**Reviewed:** <environment, build, routes, tasks, devices, themes>
**Not checked:** <what and why>

| # | Severity | Area | Where | Evidence | Effect on the user | Fix | Effort |
|---|---|---|---|---|---|---|---|
| 1 | High | Flow | /orders/new | submit with 500: form clears (shot 04) | all input lost | keep values, show retry | S |

## What works
## Fix order
1. Quick wins  2. Shared causes  3. Structural work
```

Areas: Flow, Layout, Visual, Motion, Accessibility, Performance, SEO, Security, Structure. Effort: S (hours), M (days), L (more).

## 2. Severity rubric

- **Critical** - a top task cannot be completed, data is lost or exposed.
- **High** - a top task is badly hindered, or a group of users is shut out (keyboard, screen reader, small screen).
- **Medium** - friction, confusion or inconsistency users will notice; a workaround exists.
- **Low** - polish.
- **Info** - an observation or an option, not a defect.

## 3. Capture script

Playwright, run from outside the reviewed repository so nothing is added to it. Adjust routes and sign-in.

```ts
import { chromium } from "playwright";

const base = process.env.BASE_URL!;
const routes = ["/", "/settings"];
const browser = await chromium.launch();
for (const width of [320, 768, 1280, 1920]) {
  for (const scheme of ["light", "dark"] as const) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, colorScheme: scheme });
    page.on("console", (m) => m.type() === "error" && console.log("console", width, m.text()));
    page.on("response", (r) => r.status() >= 400 && console.log("http", r.status(), r.url()));
    for (const route of routes) {
      await page.goto(base + route, { waitUntil: "networkidle" });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
      if (overflow) console.log("overflow", width, route);
      const name = route.replace(/\W+/g, "_") || "root";
      await page.screenshot({ path: `shots/${name}-${width}-${scheme}.png`, fullPage: true });
    }
    await page.close();
  }
}
await browser.close();
```

`networkidle` is not proof of content on pages that poll or stream: wait for a known element instead. A theme toggled by class needs the app's own switch, not `colorScheme`.

## 4. Forcing states

```ts
await page.route("**/api/orders**", (r) => r.fulfill({ status: 500, body: "{}" })); // error
await page.route("**/api/orders**", (r) => r.fulfill({ json: { items: [] } }));     // empty
await page.route("**/api/orders**", () => {});                                      // loading
await page.context().setOffline(true);                                              // offline
await page.emulateMedia({ reducedMotion: "reduce" });
```

Requests made by the server (server rendering) are not intercepted by the browser: seed data or point the app at a stub.

## 5. Measurements

| What | Tool |
|---|---|
| Accessibility rules | `@axe-core/playwright` per screen and theme |
| LCP, CLS, Total Blocking Time | `lighthouse <url> --output=json` on a production build, several runs, take the median |
| Interaction and frame cost | Performance panel trace with CPU throttling |
| Bundle size per route | the framework's build output or a bundle analyzer |
| Security headers | `curl -sI <url>` |

## 6. Source sweeps

Leads to confirm in the browser, not findings by themselves.

```bash
rg -n '#[0-9a-fA-F]{6}\b|rgb\(' src          # colors outside tokens
rg -n -e '-\[[0-9]+px\]' src                  # one-off sizes
rg -n 'transition-all|transition:\s*all' src
rg -n '<div[^>]*onClick' src
rg -n 'outline-none|outline:\s*none' src      # check each has a focus style
```
