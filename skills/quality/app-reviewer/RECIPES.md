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
widths = [320, 390, 768, 1440]
themes = ["light", "dark"]
theme_key = "ui-theme"            # localStorage key, when the theme is not the OS setting
storage_state = "auth.json"       # signed-in session; never commit it
reduced_motion = "reduce"         # "no-preference" to review motion, which the default hides

[[routes]]
name = "orders"
path = "/orders"
ready = "table tbody tr"          # real content, not a spinner or an idle network
```

- `--only <name>` re-captures one route after a fix; `--full` for long pages.
- Overflow is checked by element edge as well as by page width, so a body with `overflow-x: clip` does not hide it. A missed `ready` selector is named in the report.
- Run `python3 -m unittest discover -s tests` in this skill's folder to test the script (needs Playwright and Pillow).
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

Step 1 of the [source-sweep entry order](SKILL.md#audit-guides---read-the-file-that-matches-the-surface): quick web CSS/HTML leads to confirm in the browser, not findings by themselves. Follow with [WEB_UI §5](WEB_UI.md#5-static-sweep-and-raised-surface-contrast-math) for source-first web audits or [MOBILE §7](MOBILE.md#7-source-sweeps-android-compose-and-ios-swiftui) for native mobile.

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

## 8. Stylesheet gate

`scripts/check-css.mjs` reads a JSON config and the source roots. It reports the problems a compiler cannot see in CSS:
a class no source names, a `var(--x)` no stylesheet defines, `!important` outside the one file that needs it, a settled
value written as a literal, and a stylesheet no import reaches.

```bash
node scripts/check-css.mjs --config gate.json src e2e
```

- **Settled values come from the app's own token file**, one list per property, written as the token it equals. A
  value the scale has not settled is not policed.
- **False positives are declared, not ignored**: `classAllow` (drawn by a third party, with the reason), `inlineVars`
  (set from code, with the file), `foreignPrefixes`, `dynamicPrefixes`. Never widen a global ignore to silence one.
- **A class is alive only if a source names it.** A selector in another stylesheet does not keep it alive; a rule
  "used" only by another dead rule is dead too.
- Put the command in the app's test task, so it runs with the typecheck.

## 9. Triage before reporting

A gate finding or a dead-looking rule is a lead until it is checked:

1. Search the whole repository for the word, not only the sources the gate reads. Mockups, generated pages and
   documents name classes too. Use quoted patterns; an unquoted glob fails in some shells.
2. Check what the rule can still match: a `:not(.dead)` clause matches anything the rest of the selector matches, so the
   rule stays live without it; a selector behind a comment still counts; a rule inside `@media` counts.
3. Remove with a script that understands braces and prints every selector it drops. A hand edit of a long sheet
   loses rules that look like neighbours.
4. Recheck the gate, then typecheck, tests and the build.
5. A removed rule changes no rendering only if no element ever matched it. Say so in the report, and take a screenshot
   when the change touches a shared look.

## 10. Before and after

For a change that should not move the look:

- Capture the same manifest on the old and the new version, at the same widths and themes ([section 3](#3-capture)).
- Count the pixels that differ per screen. A zero where nothing should move is the proof; a non-zero count is a
  claim to explain.
- Look at one image from each side before trusting a count. A missing font or an unloaded image makes a large,
  false difference.
- Wait for real content (`ready` selectors and fonts), never a fixed timer: a capture taken during loading shows a
  difference that is not there.
- Keep the captures out of version control.

## 11. Design inventory

`python3 scripts/inventory.py app.toml --src <app dir> --out inventory.md [--width 1440]`, with the app running and the
manifest of [section 3](#3-capture) (supports `storage_state`, `themes`, `theme_key`, `init_script`, `reduced_motion`, and
`networkidle` when `ready` is omitted). It measures every route at one width and reads the source, and prints one report:

- **Rendered:** distinct font families, sizes, weights, colors, backgrounds, radii and shadows; the control variants with
  their height, radius, size and border; heading levels with more than one style.
- **Source:** CSS variables used but never defined, color literals outside theme files, arbitrary Tailwind values, raw
  `button`/`input`/`select`/`textarea`/`table`/`dialog` outside a `components/ui` folder, components over 300 lines, and
  component names repeated in several folders.

Read it as a list of leads, then check each one in the browser or the code ([section 1](SKILL.md#1-ground-rules)).

- A variable counts as defined when a package imported by the source defines it (`@import "pkg";` or `import "@scope/pkg"`).
  Packages are looked up in `<app dir>/node_modules` and parent workspace `node_modules` directories; install missing
  packages first, or their variables show as undefined.
- Mark a dev-only overlay with `data-inventory-skip` to leave it out of the rendered counts.
- The `undefined` list hides names a framework generates at runtime (`--tw-`, `--radix-`, `--color-`, `--spacing`,
  `--font-`, `--text-`, `--radius`); a real gap with one of these prefixes is missed.
- The rendered part is one width; run it again at 390 and 320 for a phone finding.
- Tests: `python3 -m unittest discover -s tests` in this skill's folder.
