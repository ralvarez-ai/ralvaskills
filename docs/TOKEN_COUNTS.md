---
status: active
project: ralvaskills
date: 2027-01-01
related: []
---

# SKILL.md Token Estimates

> Auto-generated. **Do not edit by hand.** Run `task tokens` to refresh.
>
> Estimate: ~4 bytes/token for bodies, ~3 bytes/token for descriptions (Claude tokenizer). Actual range ±15%.

_Last updated: 2027-01-01 · 84 skills · 17 bundles_

## Load model

Description tokens hit **every turn** for installed skills. Body tokens are paid only when a skill is actually invoked. Side files are never auto-loaded.

| What | When loaded | Estimated tokens |
|---|---|---:|
| All `SKILL.md` bodies | Only when invoked | ~242198 |
| All side files (`STACK` + `RECIPES` + topic files) | On-demand only | ~281916 |
| All `description:` fields (every skill) | Every turn, if all installed | ~10739 |

## Session profiles

Budgets: **global ≤ 1500** desc tokens (paid by every project), **session ≤ 2200** desc tokens (global + one project bundle). Status: `ok` < 90% · `warn` ≥ 90% · `OVER` ≥ 100%.

**Global baseline** (`rsk install global --global`): 18 skills · ~1500 / 1500 desc tokens every turn (`OVER`) · ~39365 body tokens if all invoked.

Per-project bundle additions on top of the global baseline:

| Bundle | Skills | + Desc tkns / turn | Session total | Budget | Status |
|---|---:|---:|---:|---:|---:|
| `android-audit` *(+7 missing)* | 0 | +0 | ~1500 | 2200 | `ok` |
| `docs` *(+5 external)* | 1 | +94 | ~1594 | 2200 | `ok` |
| `event-driven` | 2 | +165 | ~1665 | 2200 | `ok` |
| `observability` | 2 | +195 | ~1695 | 2200 | `ok` |
| `android` *(+4 missing)* | 2 | +280 | ~1780 | 2200 | `ok` |
| `python-cli` | 3 | +305 | ~1805 | 2200 | `ok` |
| `ros2` | 3 | +359 | ~1859 | 2200 | `ok` |
| `code-review` | 4 | +360 | ~1860 | 2200 | `ok` |
| `llm-app` *(+2 missing)* | 4 | +404 | ~1904 | 2200 | `ok` |
| `go-cli` | 3 | +477 | ~1977 | 2200 | `ok` |
| `python-grpc` | 5 | +512 | ~2012 | 2200 | `warn` |
| `fastapi` | 5 | +580 | ~2080 | 2200 | `warn` |
| `go-grpc` | 5 | +684 | ~2184 | 2200 | `warn` |
| `design` *(+1 external)* | 5 | +723 | ~2223 | 2200 | `OVER` |
| `gin` | 5 | +740 | ~2240 | 2200 | `OVER` |
| `nethttp` | 5 | +751 | ~2251 | 2200 | `OVER` |

## Personal / unbundled skills

These skills are not part of any bundle. They are installed individually with `rsk install <name> --include personal` and their desc tokens are only paid when explicitly installed.

| Skill | Category | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---|---:|---:|---:|
| `mcp-architect` | protocols | ~10291 | ~315 | ~17434 |
| `manim-architect` | frameworks | ~2613 | ~260 | ~6858 |
| `explainer-designer` | frontend | ~2638 | ~244 | ~4774 |
| `backend-performance-architect` | quality | ~3929 | ~239 | ~4437 |
| `motion-designer` | frontend | ~3328 | ~229 | ~3125 |
| `mockup-architect` | frontend | ~3497 | ~222 | ~448 |
| `landing-page-designer` | frontend | ~4742 | ~201 | ~2371 |
| `website-concept-designer` | frontend | ~2762 | ~168 | ~1401 |
| `narration-writer` | frontend | ~3173 | ~167 | ~3471 |
| `postgres-scaling-architect` | databases | ~2092 | ~157 | ~445 |
| `svg-designer` | frontend | ~2031 | ~156 | ~2021 |
| `remotion-architect` | frameworks | ~3310 | ~154 | ~5829 |
| `astro-architect` | frameworks | ~3351 | ~153 | ~5730 |
| `app-reviewer` | quality | ~2783 | ~153 | ~9312 |
| `connectrpc-architect` | protocols | ~3554 | ~153 | ~4839 |
| `docs-architect` | workflows | ~2176 | ~152 | ~5913 |
| `app-planner` | frontend | ~1719 | ~151 | ~609 |
| `secrets-architect` | infra | ~3133 | ~150 | ~691 |
| `study-artifact-builder` | academic | ~2546 | ~149 | ~8182 |
| `aeo-reviewer` | quality | ~1580 | ~146 | ~3191 |
| `traefik-architect` | infra | ~2524 | ~146 | ~2424 |
| `test-designer` | quality | ~4067 | ~145 | ~4520 |
| `ci-cd-architect` | infra | ~3523 | ~145 | ~5572 |
| `notebook-source-writer` | workflows | ~4656 | ~140 | ~4766 |
| `typescript-architect` | languages | ~1508 | ~139 | ~617 |
| `jupyter-architect` | tooling | ~2786 | ~137 | ~3075 |
| `notify-on-finish` | tooling | ~1459 | ~135 | ~493 |
| `ml-paper-format` | academic | ~2688 | ~121 | ~2732 |
| `seo-reviewer` | quality | ~1624 | ~118 | ~3118 |
| `d2-architect` | tooling | ~1097 | ~118 | ~1415 |
| `wails-architect` | frameworks | ~2764 | ~117 | ~5496 |
| `latex-architect` | languages | ~3111 | ~116 | ~2913 |
| `comment-hygiene` | quality | ~1922 | ~114 | ~1903 |
| `hugo-architect` | frameworks | ~2914 | ~106 | ~2518 |
| `openui-architect` | frameworks | ~3346 | ~106 | ~3951 |
| `demo-deck-designer` | frontend | ~2221 | ~101 | ~6068 |
| `storybook-architect` | frontend | ~2851 | ~99 | ~2878 |
| `demo-script-designer` | frontend | ~1287 | ~95 | ~838 |
| `reveal-js-architect` | frameworks | ~2567 | ~93 | ~2034 |
| `codebase-hygiene-reviewer` | quality | ~1368 | ~89 | ~1666 |

## By category

| Category | Skills | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---:|---:|---:|---:|
| frameworks | 13 | ~42054 | ~1709 | ~49764 |
| frontend | 14 | ~39626 | ~2348 | ~51393 |
| quality | 11 | ~26855 | ~1364 | ~33207 |
| languages | 5 | ~23780 | ~698 | ~19920 |
| protocols | 4 | ~20598 | ~709 | ~30959 |
| infra | 6 | ~17569 | ~771 | ~18432 |
| tooling | 5 | ~13937 | ~663 | ~14839 |
| workflows | 7 | ~13917 | ~679 | ~16717 |
| meta | 6 | ~12872 | ~525 | ~9769 |
| refactoring | 4 | ~6885 | ~276 | ~8393 |
| databases | 2 | ~5483 | ~268 | ~3942 |
| academic | 2 | ~5234 | ~270 | ~10914 |
| design | 2 | ~5053 | ~148 | ~3673 |
| robotics | 1 | ~3142 | ~146 | ~3931 |
| messaging | 1 | ~3041 | ~82 | ~3913 |
| encoding | 1 | ~2152 | ~83 | ~2150 |

## By bundle

Catalog from `internal/config/catalog.toml`. `External` are `source = "official"` skills (e.g. `docx`, `xlsx`) that live outside this repo by design. `Missing` are `source = "local"` skills the bundle references that aren't in the local `skills/` tree.

| Bundle | Local | External | Missing | ~Body tkns (local) | ~Desc tkns (local) |
|---|---:|---:|---:|---:|---:|
| `global` | 18 | 0 | 0 | ~39365 | ~1500 |
| `docs` | 1 | 5 | 0 | ~883 | ~94 |
| `design` | 5 | 1 | 0 | ~17309 | ~723 |
| `go-grpc` | 5 | 0 | 0 | ~21397 | ~684 |
| `gin` | 5 | 0 | 0 | ~22387 | ~740 |
| `nethttp` | 5 | 0 | 0 | ~22560 | ~751 |
| `go-cli` | 3 | 0 | 0 | ~16077 | ~477 |
| `fastapi` | 5 | 0 | 0 | ~16742 | ~580 |
| `llm-app` | 4 | 0 | 2 | ~12343 | ~404 |
| `ros2` | 3 | 0 | 0 | ~10231 | ~359 |
| `python-grpc` | 5 | 0 | 0 | ~15588 | ~512 |
| `python-cli` | 3 | 0 | 0 | ~10268 | ~305 |
| `event-driven` | 2 | 0 | 0 | ~5193 | ~165 |
| `observability` | 2 | 0 | 0 | ~5279 | ~195 |
| `code-review` | 4 | 0 | 0 | ~9582 | ~360 |
| `android` | 2 | 0 | 4 | ~11411 | ~280 |
| `android-audit` | 0 | 0 | 7 | ~0 | ~0 |

## Per skill

| # | Skill | Category | Body bytes | ~Body tkns | ~Desc tkns | ~Stack tkns | ~Recipes tkns | ~Topic tkns |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `mcp-architect` | protocols | 41162 | ~10291 | ~315 | ~1599 | ~12068 | ~3767 |
| 2 | `go-architect` | languages | 39150 | ~9788 | ~250 | ~698 | ~4967 | ~8139 |
| 3 | `android-architect` | frameworks | 24067 | ~6017 | ~165 | ~769 | ~0 | ~1035 |
| 4 | `repo-tooling-architect` | tooling | 21378 | ~5416 | ~181 | ~1027 | ~2016 | ~3329 |
| 5 | `kotlin-architect` | languages | 21575 | ~5394 | ~115 | ~582 | ~0 | ~550 |
| 6 | `landing-page-designer` | frontend | 18918 | ~4742 | ~201 | ~0 | ~0 | ~2371 |
| 7 | `notebook-source-writer` | workflows | 18624 | ~4656 | ~140 | ~0 | ~4331 | ~435 |
| 8 | `react-architect` | frameworks | 18008 | ~4502 | ~101 | ~685 | ~1663 | ~762 |
| 9 | `rsk-guide` | meta | 16377 | ~4466 | ~111 | ~0 | ~0 | ~921 |
| 10 | `ui-ux-architect` | frontend | 16669 | ~4168 | ~171 | ~740 | ~2282 | ~19156 |
| 11 | `test-designer` | quality | 16267 | ~4067 | ~145 | ~0 | ~2411 | ~2109 |
| 12 | `python-architect` | languages | 15915 | ~3979 | ~78 | ~550 | ~420 | ~484 |
| 13 | `backend-performance-architect` | quality | 15716 | ~3929 | ~239 | ~0 | ~3638 | ~799 |
| 14 | `rest-api-architect` | protocols | 15185 | ~3797 | ~136 | ~676 | ~0 | ~5543 |
| 15 | `connectrpc-architect` | protocols | 14215 | ~3554 | ~153 | ~992 | ~3132 | ~715 |
| 16 | `ci-cd-architect` | infra | 14090 | ~3523 | ~145 | ~715 | ~4167 | ~690 |
| 17 | `mockup-architect` | frontend | 13699 | ~3497 | ~222 | ~0 | ~0 | ~448 |
| 18 | `nextjs-architect` | frameworks | 13718 | ~3430 | ~107 | ~598 | ~2095 | ~652 |
| 19 | `sql-architect` | databases | 13561 | ~3391 | ~111 | ~371 | ~0 | ~3126 |
| 20 | `astro-architect` | frameworks | 13343 | ~3351 | ~153 | ~862 | ~4097 | ~771 |
| 21 | `openui-architect` | frameworks | 13240 | ~3346 | ~106 | ~495 | ~2688 | ~768 |
| 22 | `token-economy` | meta | 13314 | ~3329 | ~72 | ~0 | ~2138 | ~2227 |
| 23 | `motion-designer` | frontend | 13309 | ~3328 | ~229 | ~0 | ~2362 | ~763 |
| 24 | `remotion-architect` | frameworks | 13239 | ~3310 | ~154 | ~386 | ~2792 | ~2651 |
| 25 | `cli-tool-architect` | tooling | 12699 | ~3179 | ~92 | ~666 | ~2168 | ~650 |
| 26 | `narration-writer` | frontend | 12689 | ~3173 | ~167 | ~0 | ~1987 | ~1484 |
| 27 | `ros2-architect` | robotics | 12567 | ~3142 | ~146 | ~704 | ~2514 | ~713 |
| 28 | `secrets-architect` | infra | 12248 | ~3133 | ~150 | ~0 | ~0 | ~691 |
| 29 | `latex-architect` | languages | 12443 | ~3111 | ~116 | ~407 | ~1922 | ~584 |
| 30 | `docker-architect` | infra | 12439 | ~3110 | ~135 | ~466 | ~1398 | ~1817 |
| 31 | `event-driven-architect` | messaging | 12143 | ~3041 | ~82 | ~612 | ~2720 | ~581 |
| 32 | `api-contract-reviewer` | quality | 11609 | ~2976 | ~109 | ~0 | ~0 | ~753 |
| 33 | `grpc-architect` | protocols | 11823 | ~2956 | ~105 | ~657 | ~1116 | ~694 |
| 34 | `security-reviewer` | quality | 11748 | ~2937 | ~77 | ~0 | ~670 | ~701 |
| 35 | `hugo-architect` | frameworks | 11653 | ~2914 | ~106 | ~566 | ~1407 | ~545 |
| 36 | `storybook-architect` | frontend | 11250 | ~2851 | ~99 | ~494 | ~1902 | ~482 |
| 37 | `observability-architect` | infra | 11280 | ~2838 | ~83 | ~653 | ~1387 | ~559 |
| 38 | `social-post-designer` | frontend | 11223 | ~2833 | ~180 | ~0 | ~0 | ~634 |
| 39 | `hexagonal-architecture` | design | 11019 | ~2789 | ~71 | ~0 | ~1800 | ~509 |
| 40 | `jupyter-architect` | tooling | 11141 | ~2786 | ~137 | ~450 | ~2098 | ~527 |
| 41 | `app-reviewer` | quality | 11131 | ~2783 | ~153 | ~0 | ~2266 | ~7046 |
| 42 | `wails-architect` | frameworks | 11056 | ~2764 | ~117 | ~412 | ~4335 | ~749 |
| 43 | `website-concept-designer` | frontend | 11045 | ~2762 | ~168 | ~0 | ~0 | ~1401 |
| 44 | `ml-paper-format` | academic | 10751 | ~2688 | ~121 | ~500 | ~1661 | ~571 |
| 45 | `explainer-designer` | frontend | 10552 | ~2638 | ~244 | ~0 | ~2200 | ~2574 |
| 46 | `manim-architect` | frameworks | 10449 | ~2613 | ~260 | ~361 | ~3067 | ~3430 |
| 47 | `reveal-js-architect` | frameworks | 10266 | ~2567 | ~93 | ~223 | ~1285 | ~526 |
| 48 | `study-artifact-builder` | academic | 10184 | ~2546 | ~149 | ~0 | ~3600 | ~4582 |
| 49 | `traefik-architect` | infra | 10096 | ~2524 | ~146 | ~288 | ~1463 | ~673 |
| 50 | `code-design-refactor` | refactoring | 10054 | ~2514 | ~59 | ~0 | ~0 | ~716 |
| 51 | `nethttp-architect` | frameworks | 9682 | ~2474 | ~119 | ~563 | ~1980 | ~728 |
| 52 | `fastapi-architect` | frameworks | 9859 | ~2465 | ~120 | ~557 | ~1765 | ~781 |
| 53 | `grafana-architect` | infra | 9762 | ~2441 | ~112 | ~623 | ~2139 | ~703 |
| 54 | `brand-identity-designer` | frontend | 9504 | ~2376 | ~164 | ~0 | ~0 | ~577 |
| 55 | `feature-planner` | workflows | 9171 | ~2361 | ~66 | ~0 | ~385 | ~452 |
| 56 | `performance-reviewer` | quality | 9416 | ~2354 | ~83 | ~0 | ~663 | ~1894 |
| 57 | `gin-architect` | frameworks | 9151 | ~2301 | ~108 | ~567 | ~1548 | ~600 |
| 58 | `ddd-architect` | design | 9056 | ~2264 | ~77 | ~0 | ~0 | ~1364 |
| 59 | `demo-deck-designer` | frontend | 8882 | ~2221 | ~101 | ~0 | ~1814 | ~4254 |
| 60 | `docs-architect` | workflows | 8704 | ~2176 | ~152 | ~0 | ~0 | ~5913 |
| 61 | `skill-builder` | meta | 8648 | ~2162 | ~79 | ~0 | ~2855 | ~599 |
| 62 | `protobuf-architect` | encoding | 8606 | ~2152 | ~83 | ~550 | ~1038 | ~562 |
| 63 | `postgres-scaling-architect` | databases | 8365 | ~2092 | ~157 | ~0 | ~0 | ~445 |
| 64 | `svg-designer` | frontend | 8109 | ~2031 | ~156 | ~0 | ~1466 | ~555 |
| 65 | `comment-hygiene` | quality | 7625 | ~1922 | ~114 | ~0 | ~1410 | ~493 |
| 66 | `improve-codebase-architecture` | refactoring | 7291 | ~1823 | ~60 | ~0 | ~0 | ~4486 |
| 67 | `design-patterns` | refactoring | 7280 | ~1820 | ~64 | ~0 | ~0 | ~2713 |
| 68 | `app-planner` | frontend | 6876 | ~1719 | ~151 | ~0 | ~309 | ~300 |
| 69 | `seo-reviewer` | quality | 6496 | ~1624 | ~118 | ~0 | ~2643 | ~475 |
| 70 | `aeo-reviewer` | quality | 6318 | ~1580 | ~146 | ~0 | ~2676 | ~515 |
| 71 | `tdd` | workflows | 5882 | ~1532 | ~69 | ~0 | ~0 | ~2059 |
| 72 | `typescript-architect` | languages | 6029 | ~1508 | ~139 | ~160 | ~0 | ~457 |
| 73 | `notify-on-finish` | tooling | 5477 | ~1459 | ~135 | ~0 | ~0 | ~493 |
| 74 | `adhd-mode` | meta | 5613 | ~1404 | ~75 | ~0 | ~0 | ~343 |
| 75 | `codebase-hygiene-reviewer` | quality | 5470 | ~1368 | ~89 | ~0 | ~1189 | ~477 |
| 76 | `blast-radius-reviewer` | quality | 5259 | ~1315 | ~91 | ~0 | ~0 | ~379 |
| 77 | `demo-script-designer` | frontend | 4989 | ~1287 | ~95 | ~0 | ~0 | ~838 |
| 78 | `commit-author` | workflows | 4803 | ~1201 | ~81 | ~0 | ~0 | ~509 |
| 79 | `d2-architect` | tooling | 4388 | ~1097 | ~118 | ~137 | ~806 | ~472 |
| 80 | `guardrail-builder` | workflows | 4017 | ~1005 | ~108 | ~0 | ~0 | ~401 |
| 81 | `grill-with-docs` | workflows | 3941 | ~986 | ~63 | ~0 | ~0 | ~2232 |
| 82 | `unslop` | meta | 3531 | ~883 | ~94 | ~0 | ~0 | ~338 |
| 83 | `logic-cleaner` | refactoring | 2910 | ~728 | ~93 | ~0 | ~0 | ~478 |
| 84 | `caveman` | meta | 2511 | ~628 | ~94 | ~0 | ~0 | ~348 |

**Totals:** 963918 body bytes · ~242198 body tokens · ~10739 desc tokens · ~281916 side tokens

## Topic files

Side files in a skill directory other than `STACK.md` and `RECIPES.md` — typically topic-specific reference docs referenced by name from `SKILL.md` (e.g. `PAYLOADS.md`, `AUTH_PATTERNS.md`). These contribute to the `~Topic tkns` column above and are loaded only when the parent skill chooses to read them.

- `ui-ux-architect` (~19156 tokens total):
  - `PLATFORMS.md` — ~2911 tokens
  - `MOBILE.md` — ~2455 tokens
  - `MOTION.md` — ~2141 tokens
  - `LAYOUT.md` — ~2129 tokens
  - `AI_UX.md` — ~1904 tokens
  - `IDE.md` — ~1879 tokens
  - `FLOW.md` — ~1721 tokens
  - `AGENTIC_DESIGN.md` — ~1618 tokens
  - `VISUAL.md` — ~1609 tokens
  - `DIGEST.md` — ~789 tokens
- `go-architect` (~8139 tokens total):
  - `LAYOUTS.md` — ~7339 tokens
  - `DIGEST.md` — ~800 tokens
- `app-reviewer` (~7046 tokens total):
  - `WEB_UI.md` — ~3282 tokens
  - `MOBILE.md` — ~3213 tokens
  - `DIGEST.md` — ~551 tokens
- `docs-architect` (~5913 tokens total):
  - `BACKLOG.md` — ~2350 tokens
  - `MIGRATION.md` — ~1080 tokens
  - `TEMPLATES.md` — ~1054 tokens
  - `FRONTMATTER.md` — ~744 tokens
  - `DIGEST.md` — ~685 tokens
- `rest-api-architect` (~5543 tokens total):
  - `CONCURRENCY.md` — ~1323 tokens
  - `IDEMPOTENCY.md` — ~1201 tokens
  - `PAYLOADS.md` — ~848 tokens
  - `AUTH_PATTERNS.md` — ~803 tokens
  - `STATUS_CODES.md` — ~730 tokens
  - `DIGEST.md` — ~638 tokens
- `study-artifact-builder` (~4582 tokens total):
  - `PIPELINES.md` — ~2239 tokens
  - `DATASETS.md` — ~1858 tokens
  - `DIGEST.md` — ~485 tokens
- `improve-codebase-architecture` (~4486 tokens total):
  - `HTML_REPORT.md` — ~1695 tokens
  - `LANGUAGE.md` — ~947 tokens
  - `INTERFACE_DESIGN.md` — ~676 tokens
  - `DEEPENING.md` — ~639 tokens
  - `DIGEST.md` — ~529 tokens
- `demo-deck-designer` (~4254 tokens total):
  - `LAYOUTS.md` — ~3734 tokens
  - `DIGEST.md` — ~520 tokens
- `mcp-architect` (~3767 tokens total):
  - `SURFACES.md` — ~3058 tokens
  - `DIGEST.md` — ~709 tokens
- `manim-architect` (~3430 tokens total):
  - `TRAPS.md` — ~1727 tokens
  - `FRAMEWORK.md` — ~1061 tokens
  - `DIGEST.md` — ~642 tokens
- `repo-tooling-architect` (~3329 tokens total):
  - `TASKFILE.md` — ~2617 tokens
  - `DIGEST.md` — ~712 tokens
- `sql-architect` (~3126 tokens total):
  - `POSTGRES.md` — ~1687 tokens
  - `DIGEST.md` — ~799 tokens
  - `ENGINES.md` — ~640 tokens
- `design-patterns` (~2713 tokens total):
  - `PATTERNS.md` — ~2197 tokens
  - `DIGEST.md` — ~516 tokens
- `remotion-architect` (~2651 tokens total):
  - `EXPLAINERS.md` — ~1967 tokens
  - `DIGEST.md` — ~684 tokens
- `explainer-designer` (~2574 tokens total):
  - `VISUAL.md` — ~1212 tokens
  - `LEARNERS.md` — ~688 tokens
  - `DIGEST.md` — ~674 tokens
- `landing-page-designer` (~2371 tokens total):
  - `REFERENCE.md` — ~1597 tokens
  - `DIGEST.md` — ~774 tokens
- `grill-with-docs` (~2232 tokens total):
  - `CONTEXT_FORMAT.md` — ~874 tokens
  - `ADR_FORMAT.md` — ~841 tokens
  - `DIGEST.md` — ~517 tokens
- `token-economy` (~2227 tokens total):
  - `GUARDRAILS.md` — ~961 tokens
  - `TOOLS.md` — ~656 tokens
  - `DIGEST.md` — ~610 tokens
- `test-designer` (~2109 tokens total):
  - `LANGUAGES.md` — ~1452 tokens
  - `DIGEST.md` — ~657 tokens
- `tdd` (~2059 tokens total):
  - `DIGEST.md` — ~546 tokens
  - `TESTS.md` — ~492 tokens
  - `MOCKING.md` — ~431 tokens
  - `DEEP_MODULES.md` — ~320 tokens
  - `INTERFACE_DESIGN.md` — ~163 tokens
  - `REFACTORING.md` — ~107 tokens
- `performance-reviewer` (~1894 tokens total):
  - `BENCHMARKS.md` — ~1342 tokens
  - `DIGEST.md` — ~552 tokens
- `docker-architect` (~1817 tokens total):
  - `CHECKLIST.md` — ~1164 tokens
  - `DIGEST.md` — ~653 tokens
- `narration-writer` (~1484 tokens total):
  - `DIGEST.md` — ~752 tokens
  - `CONVERSATIONAL.md` — ~732 tokens
- `website-concept-designer` (~1401 tokens total):
  - `REFERENCE.md` — ~747 tokens
  - `DIGEST.md` — ~654 tokens
- `ddd-architect` (~1364 tokens total):
  - `PATTERNS.md` — ~748 tokens
  - `DIGEST.md` — ~616 tokens
- `android-architect` (~1035 tokens total):
  - `DIGEST.md` — ~1035 tokens
- `rsk-guide` (~921 tokens total):
  - `DIGEST.md` — ~673 tokens
  - `REFERENCE.md` — ~248 tokens
- `demo-script-designer` (~838 tokens total):
  - `DIGEST.md` — ~421 tokens
  - `REFERENCE.md` — ~417 tokens
- `backend-performance-architect` (~799 tokens total):
  - `DIGEST.md` — ~799 tokens
- `fastapi-architect` (~781 tokens total):
  - `DIGEST.md` — ~781 tokens
- `astro-architect` (~771 tokens total):
  - `DIGEST.md` — ~771 tokens
- `openui-architect` (~768 tokens total):
  - `DIGEST.md` — ~768 tokens
- `motion-designer` (~763 tokens total):
  - `DIGEST.md` — ~763 tokens
- `react-architect` (~762 tokens total):
  - `DIGEST.md` — ~762 tokens
- `api-contract-reviewer` (~753 tokens total):
  - `DIGEST.md` — ~753 tokens
- `wails-architect` (~749 tokens total):
  - `DIGEST.md` — ~749 tokens
- `nethttp-architect` (~728 tokens total):
  - `DIGEST.md` — ~728 tokens
- `code-design-refactor` (~716 tokens total):
  - `DIGEST.md` — ~461 tokens
  - `REFERENCE.md` — ~255 tokens
- `connectrpc-architect` (~715 tokens total):
  - `DIGEST.md` — ~715 tokens
- `ros2-architect` (~713 tokens total):
  - `DIGEST.md` — ~713 tokens
- `grafana-architect` (~703 tokens total):
  - `DIGEST.md` — ~703 tokens
- `security-reviewer` (~701 tokens total):
  - `DIGEST.md` — ~701 tokens
- `grpc-architect` (~694 tokens total):
  - `DIGEST.md` — ~694 tokens
- `secrets-architect` (~691 tokens total):
  - `DIGEST.md` — ~691 tokens
- `ci-cd-architect` (~690 tokens total):
  - `DIGEST.md` — ~690 tokens
- `traefik-architect` (~673 tokens total):
  - `DIGEST.md` — ~673 tokens
- `nextjs-architect` (~652 tokens total):
  - `DIGEST.md` — ~652 tokens
- `cli-tool-architect` (~650 tokens total):
  - `DIGEST.md` — ~650 tokens
- `social-post-designer` (~634 tokens total):
  - `DIGEST.md` — ~634 tokens
- `gin-architect` (~600 tokens total):
  - `DIGEST.md` — ~600 tokens
- `skill-builder` (~599 tokens total):
  - `DIGEST.md` — ~599 tokens
- `latex-architect` (~584 tokens total):
  - `DIGEST.md` — ~584 tokens
- `event-driven-architect` (~581 tokens total):
  - `DIGEST.md` — ~581 tokens
- `brand-identity-designer` (~577 tokens total):
  - `DIGEST.md` — ~577 tokens
- `ml-paper-format` (~571 tokens total):
  - `DIGEST.md` — ~571 tokens
- `protobuf-architect` (~562 tokens total):
  - `DIGEST.md` — ~562 tokens
- `observability-architect` (~559 tokens total):
  - `DIGEST.md` — ~559 tokens
- `svg-designer` (~555 tokens total):
  - `DIGEST.md` — ~555 tokens
- `kotlin-architect` (~550 tokens total):
  - `DIGEST.md` — ~550 tokens
- `hugo-architect` (~545 tokens total):
  - `DIGEST.md` — ~545 tokens
- `jupyter-architect` (~527 tokens total):
  - `DIGEST.md` — ~527 tokens
- `reveal-js-architect` (~526 tokens total):
  - `DIGEST.md` — ~526 tokens
- `aeo-reviewer` (~515 tokens total):
  - `DIGEST.md` — ~515 tokens
- `commit-author` (~509 tokens total):
  - `DIGEST.md` — ~509 tokens
- `hexagonal-architecture` (~509 tokens total):
  - `DIGEST.md` — ~509 tokens
- `notify-on-finish` (~493 tokens total):
  - `DIGEST.md` — ~493 tokens
- `comment-hygiene` (~493 tokens total):
  - `DIGEST.md` — ~493 tokens
- `python-architect` (~484 tokens total):
  - `DIGEST.md` — ~484 tokens
- `storybook-architect` (~482 tokens total):
  - `DIGEST.md` — ~482 tokens
- `logic-cleaner` (~478 tokens total):
  - `DIGEST.md` — ~478 tokens
- `codebase-hygiene-reviewer` (~477 tokens total):
  - `DIGEST.md` — ~477 tokens
- `seo-reviewer` (~475 tokens total):
  - `DIGEST.md` — ~475 tokens
- `d2-architect` (~472 tokens total):
  - `DIGEST.md` — ~472 tokens
- `typescript-architect` (~457 tokens total):
  - `DIGEST.md` — ~457 tokens
- `feature-planner` (~452 tokens total):
  - `DIGEST.md` — ~452 tokens
- `mockup-architect` (~448 tokens total):
  - `DIGEST.md` — ~448 tokens
- `postgres-scaling-architect` (~445 tokens total):
  - `DIGEST.md` — ~445 tokens
- `notebook-source-writer` (~435 tokens total):
  - `DIGEST.md` — ~435 tokens
- `guardrail-builder` (~401 tokens total):
  - `DIGEST.md` — ~401 tokens
- `blast-radius-reviewer` (~379 tokens total):
  - `DIGEST.md` — ~379 tokens
- `caveman` (~348 tokens total):
  - `DIGEST.md` — ~348 tokens
- `adhd-mode` (~343 tokens total):
  - `DIGEST.md` — ~343 tokens
- `unslop` (~338 tokens total):
  - `DIGEST.md` — ~338 tokens
- `app-planner` (~300 tokens total):
  - `DIGEST.md` — ~300 tokens

## Skills to consider trimming

Body > 2500 tokens — consider moving examples to `RECIPES.md` or topic files:

- `mcp-architect` (~10291 body tokens)
- `go-architect` (~9788 body tokens)
- `android-architect` (~6017 body tokens)
- `repo-tooling-architect` (~5416 body tokens)
- `kotlin-architect` (~5394 body tokens)
- `landing-page-designer` (~4742 body tokens)
- `notebook-source-writer` (~4656 body tokens)
- `react-architect` (~4502 body tokens)
- `rsk-guide` (~4466 body tokens)
- `ui-ux-architect` (~4168 body tokens)
- `test-designer` (~4067 body tokens)
- `python-architect` (~3979 body tokens)
- `backend-performance-architect` (~3929 body tokens)
- `rest-api-architect` (~3797 body tokens)
- `connectrpc-architect` (~3554 body tokens)
- `ci-cd-architect` (~3523 body tokens)
- `mockup-architect` (~3497 body tokens)
- `nextjs-architect` (~3430 body tokens)
- `sql-architect` (~3391 body tokens)
- `astro-architect` (~3351 body tokens)
- `openui-architect` (~3346 body tokens)
- `token-economy` (~3329 body tokens)
- `motion-designer` (~3328 body tokens)
- `remotion-architect` (~3310 body tokens)
- `cli-tool-architect` (~3179 body tokens)
- `narration-writer` (~3173 body tokens)
- `ros2-architect` (~3142 body tokens)
- `secrets-architect` (~3133 body tokens)
- `latex-architect` (~3111 body tokens)
- `docker-architect` (~3110 body tokens)
- `event-driven-architect` (~3041 body tokens)
- `api-contract-reviewer` (~2976 body tokens)
- `grpc-architect` (~2956 body tokens)
- `security-reviewer` (~2937 body tokens)
- `hugo-architect` (~2914 body tokens)
- `storybook-architect` (~2851 body tokens)
- `observability-architect` (~2838 body tokens)
- `social-post-designer` (~2833 body tokens)
- `hexagonal-architecture` (~2789 body tokens)
- `jupyter-architect` (~2786 body tokens)
- `app-reviewer` (~2783 body tokens)
- `wails-architect` (~2764 body tokens)
- `website-concept-designer` (~2762 body tokens)
- `ml-paper-format` (~2688 body tokens)
- `explainer-designer` (~2638 body tokens)
- `manim-architect` (~2613 body tokens)
- `reveal-js-architect` (~2567 body tokens)
- `study-artifact-builder` (~2546 body tokens)
- `traefik-architect` (~2524 body tokens)
- `code-design-refactor` (~2514 body tokens)

Heaviest 10 descriptions — each desc token is paid every turn for any session that installs the skill:

- `mcp-architect` (~315 desc tokens)
- `manim-architect` (~260 desc tokens)
- `go-architect` (~250 desc tokens)
- `explainer-designer` (~244 desc tokens)
- `backend-performance-architect` (~239 desc tokens)
- `motion-designer` (~229 desc tokens)
- `mockup-architect` (~222 desc tokens)
- `landing-page-designer` (~201 desc tokens)
- `repo-tooling-architect` (~181 desc tokens)
- `social-post-designer` (~180 desc tokens)

## Notes

- **Body tokens** cost only when the skill is invoked in a session.
- **Description tokens** cost every turn for any session that has the skill installed. The cost depends on which bundles are installed, not on the corpus total.
- Side files (`STACK.md`, `RECIPES.md`, topic files) are never auto-loaded; they cost 0 per turn.
- For exact counts: run each file through [`tiktoken`](https://github.com/openai/tiktoken) with `cl100k_base`.
