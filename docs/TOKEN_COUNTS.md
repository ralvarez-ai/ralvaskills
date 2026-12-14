---
status: active
project: ralvaskills
date: 2026-12-14
related: []
---

# SKILL.md Token Estimates

> Auto-generated. **Do not edit by hand.** Run `task tokens` to refresh.
>
> Estimate: ~4 bytes/token for bodies, ~3 bytes/token for descriptions (Claude tokenizer). Actual range ±15%.

_Last updated: 2026-12-14 · 70 skills · 15 bundles_

## Load model

Description tokens hit **every turn** for installed skills. Body tokens are paid only when a skill is actually invoked. Side files are never auto-loaded.

| What | When loaded | Estimated tokens |
|---|---|---:|
| All `SKILL.md` bodies | Only when invoked | ~168139 |
| All side files (`STACK` + `RECIPES` + topic files) | On-demand only | ~195142 |
| All `description:` fields (every skill) | Every turn, if all installed | ~8037 |

## Session profiles

Budgets: **global ≤ 1500** desc tokens (paid by every project), **session ≤ 2200** desc tokens (global + one project bundle). Status: `ok` < 90% · `warn` ≥ 90% · `OVER` ≥ 100%.

**Global baseline** (`rsk install global --global`): 18 skills · ~1390 / 1500 desc tokens every turn (`warn`) · ~32822 body tokens if all invoked.

Per-project bundle additions on top of the global baseline:

| Bundle | Skills | + Desc tkns / turn | Session total | Budget | Status |
|---|---:|---:|---:|---:|---:|
| `docs` *(+5 external)* | 1 | +94 | ~1484 | 2200 | `ok` |
| `observability` | 2 | +150 | ~1540 | 2200 | `ok` |
| `event-driven` | 2 | +165 | ~1555 | 2200 | `ok` |
| `python-cli` | 3 | +305 | ~1695 | 2200 | `ok` |
| `design` *(+1 external)* | 3 | +318 | ~1708 | 2200 | `ok` |
| `ros2` | 3 | +318 | ~1708 | 2200 | `ok` |
| `code-review` | 4 | +360 | ~1750 | 2200 | `ok` |
| `llm-app` *(+2 missing)* | 4 | +404 | ~1794 | 2200 | `ok` |
| `go-cli` | 3 | +461 | ~1851 | 2200 | `ok` |
| `python-grpc` | 5 | +490 | ~1880 | 2200 | `ok` |
| `fastapi` | 5 | +523 | ~1913 | 2200 | `ok` |
| `go-grpc` | 5 | +646 | ~2036 | 2200 | `warn` |
| `gin` | 5 | +667 | ~2057 | 2200 | `warn` |
| `nethttp` | 5 | +679 | ~2069 | 2200 | `warn` |

## Personal / unbundled skills

These skills are not part of any bundle. They are installed individually with `rsk install <name> --include personal` and their desc tokens are only paid when explicitly installed.

| Skill | Category | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---|---:|---:|---:|
| `mcp-architect` | protocols | ~8993 | ~300 | ~13594 |
| `manim-architect` | frameworks | ~2555 | ~260 | ~6466 |
| `explainer-designer` | frontend | ~2638 | ~244 | ~4291 |
| `backend-performance-architect` | quality | ~3393 | ~202 | ~3492 |
| `mockup-architect` | frontend | ~2285 | ~172 | ~792 |
| `narration-writer` | frontend | ~3148 | ~167 | ~3267 |
| `landing-page-designer` | frontend | ~3057 | ~165 | ~1134 |
| `remotion-architect` | frameworks | ~3310 | ~154 | ~5358 |
| `connectrpc-architect` | protocols | ~3028 | ~153 | ~3745 |
| `study-artifact-builder` | academic | ~2546 | ~149 | ~7193 |
| `traefik-architect` | infra | ~2166 | ~146 | ~1702 |
| `ci-cd-architect` | infra | ~3061 | ~145 | ~4661 |
| `docs-architect` | workflows | ~1657 | ~143 | ~5806 |
| `jupyter-architect` | tooling | ~2552 | ~137 | ~2430 |
| `notify-on-finish` | tooling | ~1443 | ~135 | ~488 |
| `secrets-architect` | infra | ~2550 | ~131 | ~558 |
| `astro-architect` | frameworks | ~3040 | ~131 | ~4478 |
| `website-concept-designer` | frontend | ~2278 | ~131 | ~1197 |
| `web-app-reviewer` | quality | ~1748 | ~124 | ~2439 |
| `web-app-planner` | frontend | ~1142 | ~121 | ~373 |
| `ml-paper-format` | academic | ~2537 | ~121 | ~2203 |
| `wails-architect` | frameworks | ~2481 | ~117 | ~4592 |
| `latex-architect` | languages | ~3009 | ~115 | ~2714 |
| `test-designer` | quality | ~2963 | ~107 | ~3045 |
| `hugo-architect` | frameworks | ~2695 | ~106 | ~1830 |
| `demo-deck-designer` | frontend | ~2221 | ~101 | ~6015 |
| `comment-hygiene` | quality | ~1796 | ~96 | ~1638 |
| `demo-script-designer` | frontend | ~937 | ~95 | ~793 |
| `reveal-js-architect` | frameworks | ~2443 | ~93 | ~1726 |
| `codebase-hygiene-reviewer` | quality | ~1184 | ~89 | ~1459 |

## By category

| Category | Skills | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---:|---:|---:|---:|
| frameworks | 11 | ~28317 | ~1417 | ~36644 |
| frontend | 9 | ~20242 | ~1306 | ~25796 |
| quality | 9 | ~18959 | ~978 | ~16519 |
| protocols | 4 | ~17112 | ~659 | ~24660 |
| infra | 6 | ~14814 | ~707 | ~14283 |
| languages | 3 | ~14260 | ~427 | ~17028 |
| tooling | 4 | ~10974 | ~507 | ~10964 |
| meta | 6 | ~10664 | ~453 | ~8801 |
| workflows | 6 | ~7392 | ~530 | ~10846 |
| refactoring | 4 | ~6600 | ~276 | ~8092 |
| academic | 2 | ~5083 | ~270 | ~9396 |
| design | 2 | ~4340 | ~148 | ~2461 |
| messaging | 1 | ~2749 | ~82 | ~3166 |
| robotics | 1 | ~2685 | ~105 | ~2806 |
| databases | 1 | ~2138 | ~89 | ~1815 |
| encoding | 1 | ~1810 | ~83 | ~1865 |

## By bundle

Catalog from `internal/config/catalog.toml`. `External` are `source = "official"` skills (e.g. `docx`, `xlsx`) that live outside this repo by design. `Missing` are `source = "local"` skills the bundle references that aren't in the local `skills/` tree.

| Bundle | Local | External | Missing | ~Body tkns (local) | ~Desc tkns (local) |
|---|---:|---:|---:|---:|---:|
| `global` | 18 | 0 | 0 | ~32822 | ~1390 |
| `docs` | 1 | 5 | 0 | ~780 | ~94 |
| `design` | 3 | 1 | 0 | ~8864 | ~318 |
| `go-grpc` | 5 | 0 | 0 | ~17161 | ~646 |
| `gin` | 5 | 0 | 0 | ~17245 | ~667 |
| `nethttp` | 5 | 0 | 0 | ~17464 | ~679 |
| `go-cli` | 3 | 0 | 0 | ~13541 | ~461 |
| `fastapi` | 5 | 0 | 0 | ~12829 | ~523 |
| `llm-app` | 4 | 0 | 2 | ~10450 | ~404 |
| `ros2` | 3 | 0 | 0 | ~8870 | ~318 |
| `python-grpc` | 5 | 0 | 0 | ~12578 | ~490 |
| `python-cli` | 3 | 0 | 0 | ~8958 | ~305 |
| `event-driven` | 2 | 0 | 0 | ~4559 | ~165 |
| `observability` | 2 | 0 | 0 | ~4186 | ~150 |
| `code-review` | 4 | 0 | 0 | ~7875 | ~360 |

## Per skill

| # | Skill | Category | Body bytes | ~Body tkns | ~Desc tkns | ~Stack tkns | ~Recipes tkns | ~Topic tkns |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `mcp-architect` | protocols | 35971 | ~8993 | ~300 | ~1509 | ~11108 | ~977 |
| 2 | `go-architect` | languages | 31668 | ~7917 | ~234 | ~554 | ~4455 | ~7870 |
| 3 | `repo-tooling-architect` | tooling | 16576 | ~4206 | ~143 | ~682 | ~1849 | ~3054 |
| 4 | `backend-performance-architect` | quality | 13570 | ~3393 | ~202 | ~0 | ~2742 | ~750 |
| 5 | `python-architect` | languages | 13336 | ~3334 | ~78 | ~458 | ~203 | ~774 |
| 6 | `remotion-architect` | frameworks | 13239 | ~3310 | ~154 | ~316 | ~2588 | ~2454 |
| 7 | `react-architect` | frameworks | 12786 | ~3197 | ~101 | ~412 | ~1421 | ~556 |
| 8 | `token-economy` | meta | 12693 | ~3174 | ~72 | ~0 | ~2032 | ~2192 |
| 9 | `narration-writer` | frontend | 12592 | ~3148 | ~167 | ~0 | ~1881 | ~1386 |
| 10 | `nextjs-architect` | frameworks | 12523 | ~3131 | ~107 | ~365 | ~1833 | ~583 |
| 11 | `ci-cd-architect` | infra | 12241 | ~3061 | ~145 | ~621 | ~3511 | ~529 |
| 12 | `landing-page-designer` | frontend | 12177 | ~3057 | ~165 | ~0 | ~0 | ~1134 |
| 13 | `astro-architect` | frameworks | 12101 | ~3040 | ~131 | ~600 | ~3290 | ~588 |
| 14 | `connectrpc-architect` | protocols | 12110 | ~3028 | ~153 | ~775 | ~2418 | ~552 |
| 15 | `latex-architect` | languages | 12035 | ~3009 | ~115 | ~331 | ~1837 | ~546 |
| 16 | `test-designer` | quality | 11852 | ~2963 | ~107 | ~0 | ~1103 | ~1942 |
| 17 | `rsk-guide` | meta | 11097 | ~2956 | ~70 | ~0 | ~0 | ~738 |
| 18 | `docker-architect` | infra | 11403 | ~2851 | ~135 | ~356 | ~1041 | ~1878 |
| 19 | `cli-tool-architect` | tooling | 11073 | ~2773 | ~92 | ~509 | ~1429 | ~523 |
| 20 | `event-driven-architect` | messaging | 10975 | ~2749 | ~82 | ~513 | ~2136 | ~517 |
| 21 | `hugo-architect` | frameworks | 10777 | ~2695 | ~106 | ~399 | ~971 | ~460 |
| 22 | `ros2-architect` | robotics | 10738 | ~2685 | ~105 | ~576 | ~1707 | ~523 |
| 23 | `rest-api-architect` | protocols | 10581 | ~2646 | ~101 | ~553 | ~0 | ~4733 |
| 24 | `explainer-designer` | frontend | 10552 | ~2638 | ~244 | ~0 | ~1767 | ~2524 |
| 25 | `api-contract-reviewer` | quality | 10059 | ~2575 | ~109 | ~0 | ~0 | ~617 |
| 26 | `manim-architect` | frameworks | 10220 | ~2555 | ~260 | ~284 | ~2768 | ~3414 |
| 27 | `jupyter-architect` | tooling | 10208 | ~2552 | ~137 | ~322 | ~1640 | ~468 |
| 28 | `secrets-architect` | infra | 9916 | ~2550 | ~131 | ~0 | ~0 | ~558 |
| 29 | `study-artifact-builder` | academic | 10184 | ~2546 | ~149 | ~0 | ~2611 | ~4582 |
| 30 | `ml-paper-format` | academic | 10148 | ~2537 | ~121 | ~394 | ~1298 | ~511 |
| 31 | `ui-ux-architect` | frontend | 10142 | ~2536 | ~110 | ~421 | ~1397 | ~6116 |
| 32 | `observability-architect` | infra | 9975 | ~2511 | ~74 | ~544 | ~869 | ~498 |
| 33 | `wails-architect` | frameworks | 9923 | ~2481 | ~117 | ~335 | ~3508 | ~749 |
| 34 | `grpc-architect` | protocols | 9780 | ~2445 | ~105 | ~520 | ~863 | ~652 |
| 35 | `reveal-js-architect` | frameworks | 9771 | ~2443 | ~93 | ~146 | ~1054 | ~526 |
| 36 | `hexagonal-architecture` | design | 9484 | ~2405 | ~71 | ~0 | ~764 | ~420 |
| 37 | `code-design-refactor` | refactoring | 9574 | ~2394 | ~59 | ~0 | ~0 | ~582 |
| 38 | `mockup-architect` | frontend | 8854 | ~2285 | ~172 | ~0 | ~0 | ~792 |
| 39 | `website-concept-designer` | frontend | 9111 | ~2278 | ~131 | ~0 | ~0 | ~1197 |
| 40 | `demo-deck-designer` | frontend | 8881 | ~2221 | ~101 | ~0 | ~1767 | ~4248 |
| 41 | `feature-planner` | workflows | 8612 | ~2221 | ~66 | ~0 | ~198 | ~394 |
| 42 | `traefik-architect` | infra | 8664 | ~2166 | ~146 | ~210 | ~978 | ~514 |
| 43 | `performance-reviewer` | quality | 8632 | ~2158 | ~83 | ~0 | ~608 | ~1815 |
| 44 | `sql-architect` | databases | 8552 | ~2138 | ~89 | ~293 | ~0 | ~1522 |
| 45 | `security-reviewer` | quality | 8225 | ~2057 | ~77 | ~0 | ~535 | ~544 |
| 46 | `ddd-architect` | design | 7740 | ~1935 | ~77 | ~0 | ~0 | ~1277 |
| 47 | `nethttp-architect` | frameworks | 7521 | ~1912 | ~120 | ~401 | ~1606 | ~613 |
| 48 | `skill-builder` | meta | 7570 | ~1893 | ~71 | ~0 | ~2448 | ~492 |
| 49 | `fastapi-architect` | frameworks | 7437 | ~1860 | ~120 | ~419 | ~1014 | ~695 |
| 50 | `design-patterns` | refactoring | 7278 | ~1820 | ~64 | ~0 | ~0 | ~2638 |
| 51 | `protobuf-architect` | encoding | 7237 | ~1810 | ~83 | ~474 | ~912 | ~479 |
| 52 | `improve-codebase-architecture` | refactoring | 7204 | ~1801 | ~60 | ~0 | ~0 | ~4467 |
| 53 | `comment-hygiene` | quality | 7121 | ~1796 | ~96 | ~0 | ~1202 | ~436 |
| 54 | `web-app-reviewer` | quality | 6989 | ~1748 | ~124 | ~0 | ~2225 | ~214 |
| 55 | `gin-architect` | frameworks | 6721 | ~1693 | ~108 | ~418 | ~1264 | ~594 |
| 56 | `grafana-architect` | infra | 6699 | ~1675 | ~76 | ~407 | ~1147 | ~622 |
| 57 | `docs-architect` | workflows | 6625 | ~1657 | ~143 | ~0 | ~0 | ~5806 |
| 58 | `notify-on-finish` | tooling | 5412 | ~1443 | ~135 | ~0 | ~0 | ~488 |
| 59 | `adhd-mode` | meta | 5613 | ~1404 | ~75 | ~0 | ~0 | ~343 |
| 60 | `codebase-hygiene-reviewer` | quality | 4733 | ~1184 | ~89 | ~0 | ~1031 | ~428 |
| 61 | `web-app-planner` | frontend | 4565 | ~1142 | ~121 | ~0 | ~202 | ~171 |
| 62 | `blast-radius-reviewer` | quality | 4337 | ~1085 | ~91 | ~0 | ~0 | ~327 |
| 63 | `tdd` | workflows | 4205 | ~1082 | ~69 | ~0 | ~0 | ~1781 |
| 64 | `demo-script-designer` | frontend | 3627 | ~937 | ~95 | ~0 | ~0 | ~793 |
| 65 | `commit-author` | workflows | 3566 | ~892 | ~81 | ~0 | ~0 | ~409 |
| 66 | `unslop` | meta | 3119 | ~780 | ~94 | ~0 | ~0 | ~284 |
| 67 | `grill-with-docs` | workflows | 3104 | ~776 | ~63 | ~0 | ~0 | ~1947 |
| 68 | `guardrail-builder` | workflows | 3056 | ~764 | ~108 | ~0 | ~0 | ~311 |
| 69 | `logic-cleaner` | refactoring | 2340 | ~585 | ~93 | ~0 | ~0 | ~405 |
| 70 | `caveman` | meta | 1825 | ~457 | ~71 | ~0 | ~0 | ~272 |

**Totals:** 669225 body bytes · ~168139 body tokens · ~8037 desc tokens · ~195142 side tokens

## Topic files

Side files in a skill directory other than `STACK.md` and `RECIPES.md` — typically topic-specific reference docs referenced by name from `SKILL.md` (e.g. `PAYLOADS.md`, `AUTH_PATTERNS.md`). These contribute to the `~Topic tkns` column above and are loaded only when the parent skill chooses to read them.

- `go-architect` (~7870 tokens total):
  - `LAYOUTS.md` — ~7019 tokens
  - `DIGEST.md` — ~851 tokens
- `ui-ux-architect` (~6116 tokens total):
  - `LAYOUT.md` — ~1569 tokens
  - `FLOW.md` — ~1376 tokens
  - `MOTION.md` — ~1253 tokens
  - `VISUAL.md` — ~1210 tokens
  - `DIGEST.md` — ~708 tokens
- `docs-architect` (~5806 tokens total):
  - `BACKLOG.md` — ~2334 tokens
  - `MIGRATION.md` — ~1071 tokens
  - `TEMPLATES.md` — ~1054 tokens
  - `FRONTMATTER.md` — ~741 tokens
  - `DIGEST.md` — ~606 tokens
- `rest-api-architect` (~4733 tokens total):
  - `CONCURRENCY.md` — ~1052 tokens
  - `IDEMPOTENCY.md` — ~864 tokens
  - `PAYLOADS.md` — ~785 tokens
  - `AUTH_PATTERNS.md` — ~764 tokens
  - `STATUS_CODES.md` — ~659 tokens
  - `DIGEST.md` — ~609 tokens
- `study-artifact-builder` (~4582 tokens total):
  - `PIPELINES.md` — ~2239 tokens
  - `DATASETS.md` — ~1858 tokens
  - `DIGEST.md` — ~485 tokens
- `improve-codebase-architecture` (~4467 tokens total):
  - `HTML_REPORT.md` — ~1676 tokens
  - `LANGUAGE.md` — ~947 tokens
  - `INTERFACE_DESIGN.md` — ~676 tokens
  - `DEEPENING.md` — ~639 tokens
  - `DIGEST.md` — ~529 tokens
- `demo-deck-designer` (~4248 tokens total):
  - `LAYOUTS.md` — ~3728 tokens
  - `DIGEST.md` — ~520 tokens
- `manim-architect` (~3414 tokens total):
  - `TRAPS.md` — ~1724 tokens
  - `FRAMEWORK.md` — ~1061 tokens
  - `DIGEST.md` — ~629 tokens
- `repo-tooling-architect` (~3054 tokens total):
  - `TASKFILE.md` — ~2156 tokens
  - `DIGEST.md` — ~898 tokens
- `design-patterns` (~2638 tokens total):
  - `PATTERNS.md` — ~2122 tokens
  - `DIGEST.md` — ~516 tokens
- `explainer-designer` (~2524 tokens total):
  - `VISUAL.md` — ~1212 tokens
  - `LEARNERS.md` — ~688 tokens
  - `DIGEST.md` — ~624 tokens
- `remotion-architect` (~2454 tokens total):
  - `EXPLAINERS.md` — ~1770 tokens
  - `DIGEST.md` — ~684 tokens
- `token-economy` (~2192 tokens total):
  - `GUARDRAILS.md` — ~961 tokens
  - `TOOLS.md` — ~656 tokens
  - `DIGEST.md` — ~575 tokens
- `grill-with-docs` (~1947 tokens total):
  - `CONTEXT_FORMAT.md` — ~853 tokens
  - `ADR_FORMAT.md` — ~686 tokens
  - `DIGEST.md` — ~408 tokens
- `test-designer` (~1942 tokens total):
  - `LANGUAGES.md` — ~1452 tokens
  - `DIGEST.md` — ~490 tokens
- `docker-architect` (~1878 tokens total):
  - `CHECKLIST.md` — ~1083 tokens
  - `DIGEST.md` — ~795 tokens
- `performance-reviewer` (~1815 tokens total):
  - `BENCHMARKS.md` — ~1342 tokens
  - `DIGEST.md` — ~473 tokens
- `tdd` (~1781 tokens total):
  - `DIGEST.md` — ~421 tokens
  - `TESTS.md` — ~410 tokens
  - `MOCKING.md` — ~370 tokens
  - `DEEP_MODULES.md` — ~320 tokens
  - `INTERFACE_DESIGN.md` — ~163 tokens
  - `REFACTORING.md` — ~97 tokens
- `sql-architect` (~1522 tokens total):
  - `ENGINES.md` — ~560 tokens
  - `POSTGRES.md` — ~498 tokens
  - `DIGEST.md` — ~464 tokens
- `narration-writer` (~1386 tokens total):
  - `CONVERSATIONAL.md` — ~732 tokens
  - `DIGEST.md` — ~654 tokens
- `ddd-architect` (~1277 tokens total):
  - `PATTERNS.md` — ~745 tokens
  - `DIGEST.md` — ~532 tokens
- `website-concept-designer` (~1197 tokens total):
  - `REFERENCE.md` — ~655 tokens
  - `DIGEST.md` — ~542 tokens
- `landing-page-designer` (~1134 tokens total):
  - `DIGEST.md` — ~596 tokens
  - `REFERENCE.md` — ~538 tokens
- `mcp-architect` (~977 tokens total):
  - `DIGEST.md` — ~977 tokens
- `demo-script-designer` (~793 tokens total):
  - `REFERENCE.md` — ~417 tokens
  - `DIGEST.md` — ~376 tokens
- `mockup-architect` (~792 tokens total):
  - `DIGEST.md` — ~792 tokens
- `python-architect` (~774 tokens total):
  - `DIGEST.md` — ~774 tokens
- `backend-performance-architect` (~750 tokens total):
  - `DIGEST.md` — ~750 tokens
- `wails-architect` (~749 tokens total):
  - `DIGEST.md` — ~749 tokens
- `rsk-guide` (~738 tokens total):
  - `DIGEST.md` — ~496 tokens
  - `REFERENCE.md` — ~242 tokens
- `fastapi-architect` (~695 tokens total):
  - `DIGEST.md` — ~695 tokens
- `grpc-architect` (~652 tokens total):
  - `DIGEST.md` — ~652 tokens
- `grafana-architect` (~622 tokens total):
  - `DIGEST.md` — ~622 tokens
- `api-contract-reviewer` (~617 tokens total):
  - `DIGEST.md` — ~617 tokens
- `nethttp-architect` (~613 tokens total):
  - `DIGEST.md` — ~613 tokens
- `gin-architect` (~594 tokens total):
  - `DIGEST.md` — ~594 tokens
- `astro-architect` (~588 tokens total):
  - `DIGEST.md` — ~588 tokens
- `nextjs-architect` (~583 tokens total):
  - `DIGEST.md` — ~583 tokens
- `code-design-refactor` (~582 tokens total):
  - `DIGEST.md` — ~448 tokens
  - `REFERENCE.md` — ~134 tokens
- `secrets-architect` (~558 tokens total):
  - `DIGEST.md` — ~558 tokens
- `react-architect` (~556 tokens total):
  - `DIGEST.md` — ~556 tokens
- `connectrpc-architect` (~552 tokens total):
  - `DIGEST.md` — ~552 tokens
- `latex-architect` (~546 tokens total):
  - `DIGEST.md` — ~546 tokens
- `security-reviewer` (~544 tokens total):
  - `DIGEST.md` — ~544 tokens
- `ci-cd-architect` (~529 tokens total):
  - `DIGEST.md` — ~529 tokens
- `reveal-js-architect` (~526 tokens total):
  - `DIGEST.md` — ~526 tokens
- `cli-tool-architect` (~523 tokens total):
  - `DIGEST.md` — ~523 tokens
- `ros2-architect` (~523 tokens total):
  - `DIGEST.md` — ~523 tokens
- `event-driven-architect` (~517 tokens total):
  - `DIGEST.md` — ~517 tokens
- `traefik-architect` (~514 tokens total):
  - `DIGEST.md` — ~514 tokens
- `ml-paper-format` (~511 tokens total):
  - `DIGEST.md` — ~511 tokens
- `observability-architect` (~498 tokens total):
  - `DIGEST.md` — ~498 tokens
- `skill-builder` (~492 tokens total):
  - `DIGEST.md` — ~492 tokens
- `notify-on-finish` (~488 tokens total):
  - `DIGEST.md` — ~488 tokens
- `protobuf-architect` (~479 tokens total):
  - `DIGEST.md` — ~479 tokens
- `jupyter-architect` (~468 tokens total):
  - `DIGEST.md` — ~468 tokens
- `hugo-architect` (~460 tokens total):
  - `DIGEST.md` — ~460 tokens
- `comment-hygiene` (~436 tokens total):
  - `DIGEST.md` — ~436 tokens
- `codebase-hygiene-reviewer` (~428 tokens total):
  - `DIGEST.md` — ~428 tokens
- `hexagonal-architecture` (~420 tokens total):
  - `DIGEST.md` — ~420 tokens
- `commit-author` (~409 tokens total):
  - `DIGEST.md` — ~409 tokens
- `logic-cleaner` (~405 tokens total):
  - `DIGEST.md` — ~405 tokens
- `feature-planner` (~394 tokens total):
  - `DIGEST.md` — ~394 tokens
- `adhd-mode` (~343 tokens total):
  - `DIGEST.md` — ~343 tokens
- `blast-radius-reviewer` (~327 tokens total):
  - `DIGEST.md` — ~327 tokens
- `guardrail-builder` (~311 tokens total):
  - `DIGEST.md` — ~311 tokens
- `unslop` (~284 tokens total):
  - `DIGEST.md` — ~284 tokens
- `caveman` (~272 tokens total):
  - `DIGEST.md` — ~272 tokens
- `web-app-reviewer` (~214 tokens total):
  - `DIGEST.md` — ~214 tokens
- `web-app-planner` (~171 tokens total):
  - `DIGEST.md` — ~171 tokens

## Skills to consider trimming

Body > 2500 tokens — consider moving examples to `RECIPES.md` or topic files:

- `mcp-architect` (~8993 body tokens)
- `go-architect` (~7917 body tokens)
- `repo-tooling-architect` (~4206 body tokens)
- `backend-performance-architect` (~3393 body tokens)
- `python-architect` (~3334 body tokens)
- `remotion-architect` (~3310 body tokens)
- `react-architect` (~3197 body tokens)
- `token-economy` (~3174 body tokens)
- `narration-writer` (~3148 body tokens)
- `nextjs-architect` (~3131 body tokens)
- `ci-cd-architect` (~3061 body tokens)
- `landing-page-designer` (~3057 body tokens)
- `astro-architect` (~3040 body tokens)
- `connectrpc-architect` (~3028 body tokens)
- `latex-architect` (~3009 body tokens)
- `test-designer` (~2963 body tokens)
- `rsk-guide` (~2956 body tokens)
- `docker-architect` (~2851 body tokens)
- `cli-tool-architect` (~2773 body tokens)
- `event-driven-architect` (~2749 body tokens)
- `hugo-architect` (~2695 body tokens)
- `ros2-architect` (~2685 body tokens)
- `rest-api-architect` (~2646 body tokens)
- `explainer-designer` (~2638 body tokens)
- `api-contract-reviewer` (~2575 body tokens)
- `manim-architect` (~2555 body tokens)
- `jupyter-architect` (~2552 body tokens)
- `secrets-architect` (~2550 body tokens)
- `study-artifact-builder` (~2546 body tokens)
- `ml-paper-format` (~2537 body tokens)
- `ui-ux-architect` (~2536 body tokens)
- `observability-architect` (~2511 body tokens)

Heaviest 10 descriptions — each desc token is paid every turn for any session that installs the skill:

- `mcp-architect` (~300 desc tokens)
- `manim-architect` (~260 desc tokens)
- `explainer-designer` (~244 desc tokens)
- `go-architect` (~234 desc tokens)
- `backend-performance-architect` (~202 desc tokens)
- `mockup-architect` (~172 desc tokens)
- `narration-writer` (~167 desc tokens)
- `landing-page-designer` (~165 desc tokens)
- `remotion-architect` (~154 desc tokens)
- `connectrpc-architect` (~153 desc tokens)

## Notes

- **Body tokens** cost only when the skill is invoked in a session.
- **Description tokens** cost every turn for any session that has the skill installed. The cost depends on which bundles are installed, not on the corpus total.
- Side files (`STACK.md`, `RECIPES.md`, topic files) are never auto-loaded; they cost 0 per turn.
- For exact counts: run each file through [`tiktoken`](https://github.com/openai/tiktoken) with `cl100k_base`.
