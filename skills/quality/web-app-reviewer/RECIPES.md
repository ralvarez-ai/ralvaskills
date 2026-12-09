# Web App Reviewer - Recipes

Report format and capture how-to for [SKILL.md](SKILL.md). Loaded on demand.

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
## Backlog
<per finding: existing item that covers it, or "new">
```

Areas: Flow, Layout, Visual, Motion, Accessibility, Performance, SEO, Security, Structure. Effort: S (hours), M (days), L (more).

Check the project's backlog before reporting: a finding already filed is cited, not repeated as new, and an open item the review contradicts or makes moot is listed too.

## 2. Severity rubric

- **Critical** - a top task cannot be completed, data is lost or exposed.
- **High** - a top task is badly hindered, or a group of users is shut out (keyboard, screen reader, small screen).
- **Medium** - friction, confusion or inconsistency users will notice; a workaround exists.
- **Low** - polish.
- **Info** - an observation or an option, not a defect.

## 3. Capture

`python3 scripts/capture.py app.toml --out <dir outside the repo> --axe <axe.min.js>`, with the path to this skill's folder. It only navigates; it never clicks or submits. Needs Python Playwright with Chromium, and Pillow.

```toml
base = "http://localhost:5173"
widths = [1440, 390]
themes = ["light", "dark"]
theme_key = "ui-theme"            # localStorage key, when the theme is not the OS setting
storage_state = "auth.json"       # signed-in session; never commit it

[[routes]]
name = "orders"
path = "/orders"
ready = "table tbody tr"          # real content, not a spinner or an idle network
```

- `--only <name>` re-captures one route after a fix; `--full` for long pages.
- `axe.min.js` is in `node_modules/axe-core/` of most web projects.
- A theme switched by class rather than OS setting or `localStorage` needs `init_script`.
- A session held in `sessionStorage` also needs `init_script`; `storage_state` does not carry it.

## 4. Forcing states

Not covered by the script. Use a few lines of Playwright, or the app's mock server.

```python
page.route("**/api/orders**", lambda r: r.fulfill(status=500, body="{}"))    # error
page.route("**/api/orders**", lambda r: r.fulfill(json={"items": []}))       # empty
page.route("**/api/orders**", lambda r: None)                                # loading
page.context.set_offline(True)                                               # offline
```

A project that already uses MSW forces these with its handlers instead. Requests made by the server (server rendering) are not intercepted by the browser: seed data or point the app at a stub.

## 5. Measurements

| What | Tool |
|---|---|
| LCP, CLS, Total Blocking Time | `lighthouse <url> --output=json` on a production build, several runs, take the median |
| Interaction and frame cost | Performance panel trace with CPU throttling |
| Bundle size per route | the framework's build output or a bundle analyzer |
| Security headers | `curl -sI <url>` |

## 6. Source sweeps

Leads to confirm in the browser, not findings by themselves.

```bash
rg -n '#[0-9a-fA-F]{3,8}\b|rgb\(' src        # colors outside tokens
rg -n -e '-\[[0-9]+px\]' src                  # one-off sizes
rg -n 'transition-all|transition:\s*all' src
rg -n '<div[^>]*onClick' src
rg -n 'outline-none|outline:\s*none' src      # check each has a focus style
```

## 7. Driving flows

[Playwright CLI](https://github.com/microsoft/playwright-cli) (`npm install -g @playwright/cli`) keeps page state out of the context until asked for.

```bash
playwright-cli open http://localhost:5173/orders
playwright-cli snapshot                  # element refs
playwright-cli click e21
playwright-cli fill e35 "text" --submit
playwright-cli screenshot
playwright-cli state-save auth.json      # reuse as storage_state; never commit it
playwright-cli close
```

Without it, write the flow as a short Python Playwright script that prints what it observed.
