---
status: active
project: ralvaskills
date: 2027-01-02
related: []
---

# SKILL.md Token Estimates

> Auto-generated. **Do not edit by hand.** Run `task tokens` to refresh.
>
> Estimate: ~4 bytes/token for bodies, ~3 bytes/token for descriptions (Claude tokenizer). Actual range ±15%.

_Last updated: 2027-01-02 · 86 skills · 23 bundles_

## Load model

Description tokens hit **every turn** for installed skills. Body tokens are paid only when a skill is actually invoked. Side files are never auto-loaded.

| What | When loaded | Estimated tokens |
|---|---|---:|
| All `SKILL.md` bodies | Only when invoked | ~216392 |
| All side files (`STACK` + `RECIPES` + topic files) | On-demand only | ~316394 |
| All `description:` fields (every skill) | Every turn, if all installed | ~9489 |

## Session profiles

Budgets: **global ≤ 1500** desc tokens (paid by every project), **session ≤ 2200** desc tokens (global + one project bundle). Status: `ok` < 90% · `warn` ≥ 90% · `OVER` ≥ 100%.

**Global baseline** (`rsk install global --global`): 18 skills · ~1370 / 1500 desc tokens every turn (`warn`) · ~34230 body tokens if all invoked.

Per-project bundle additions on top of the global baseline:

| Bundle | Skills | + Desc tkns / turn | Session total | Budget | Status |
|---|---:|---:|---:|---:|---:|
| `android-audit` *(+7 missing)* | 0 | +0 | ~1370 | 2200 | `ok` |
| `docs` *(+5 external)* | 1 | +94 | ~1464 | 2200 | `ok` |
| `event-driven` | 2 | +165 | ~1535 | 2200 | `ok` |
| `observability` | 2 | +195 | ~1565 | 2200 | `ok` |
| `android` *(+4 missing)* | 2 | +280 | ~1650 | 2200 | `ok` |
| `python-cli` | 3 | +305 | ~1675 | 2200 | `ok` |
| `go-cli` | 3 | +351 | ~1721 | 2200 | `ok` |
| `ros2` | 3 | +359 | ~1729 | 2200 | `ok` |
| `code-review` | 4 | +360 | ~1730 | 2200 | `ok` |
| `llm-app` | 4 | +404 | ~1774 | 2200 | `ok` |
| `ts-web` | 4 | +446 | ~1816 | 2200 | `ok` |
| `static-site` | 4 | +487 | ~1857 | 2200 | `ok` |
| `python-grpc` | 5 | +512 | ~1882 | 2200 | `ok` |
| `video` | 4 | +537 | ~1907 | 2200 | `ok` |
| `design` *(+1 external)* | 5 | +554 | ~1924 | 2200 | `ok` |
| `go-grpc` | 5 | +558 | ~1928 | 2200 | `ok` |
| `backend` | 5 | +575 | ~1945 | 2200 | `ok` |
| `fastapi` | 5 | +580 | ~1950 | 2200 | `ok` |
| `connectrpc` | 5 | +606 | ~1976 | 2200 | `ok` |
| `gin` | 5 | +614 | ~1984 | 2200 | `warn` |
| `nethttp` | 5 | +625 | ~1995 | 2200 | `warn` |
| `web-review` | 5 | +651 | ~2021 | 2200 | `warn` |

## Personal / unbundled skills

These skills are not part of any bundle. They are installed individually with `rsk install <name> --include personal` and their desc tokens are only paid when explicitly installed.

| Skill | Category | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---|---:|---:|---:|
| `docs-architect` | workflows | ~2203 | ~152 | ~5913 |
| `app-planner` | frontend | ~1716 | ~151 | ~609 |
| `secrets-architect` | infra | ~3181 | ~150 | ~1115 |
| `study-artifact-builder` | academic | ~2546 | ~149 | ~8182 |
| `traefik-architect` | infra | ~2699 | ~146 | ~2424 |
| `ci-cd-architect` | infra | ~3523 | ~145 | ~5565 |
| `notebook-source-writer` | workflows | ~3596 | ~140 | ~5435 |
| `jupyter-architect` | tooling | ~2796 | ~137 | ~3077 |
| `notify-on-finish` | tooling | ~1456 | ~135 | ~493 |
| `mcp-architect` | protocols | ~3053 | ~134 | ~22839 |
| `ml-paper-format` | academic | ~2703 | ~121 | ~2737 |
| `motion-designer` | frontend | ~2701 | ~121 | ~5097 |
| `d2-architect` | tooling | ~1097 | ~118 | ~1415 |
| `wails-architect` | frameworks | ~2743 | ~117 | ~5499 |
| `latex-architect` | languages | ~3336 | ~116 | ~3129 |
| `comment-hygiene` | quality | ~1981 | ~114 | ~1903 |
| `mockup-kit` | frontend | ~2178 | ~112 | ~2376 |
| `svg-designer` | media | ~2043 | ~112 | ~2021 |
| `openui-architect` | frameworks | ~3240 | ~106 | ~4012 |
| `demo-deck-designer` | media | ~2237 | ~101 | ~6068 |
| `demo-script-designer` | media | ~1287 | ~95 | ~838 |
| `ai-ux-designer` | frontend | ~1941 | ~94 | ~339 |
| `reveal-js-architect` | frameworks | ~2565 | ~93 | ~2034 |
| `ide-ui-designer` | frontend | ~1896 | ~92 | ~388 |

## By category

| Category | Skills | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---:|---:|---:|---:|
| frameworks | 14 | ~42392 | ~1683 | ~55510 |
| quality | 11 | ~24666 | ~1240 | ~37490 |
| frontend | 8 | ~20662 | ~909 | ~31766 |
| infra | 6 | ~18066 | ~771 | ~18860 |
| languages | 5 | ~16691 | ~572 | ~28973 |
| media | 7 | ~15603 | ~791 | ~23740 |
| workflows | 7 | ~12871 | ~648 | ~17386 |
| protocols | 4 | ~12691 | ~528 | ~37306 |
| tooling | 5 | ~10614 | ~588 | ~15492 |
| meta | 6 | ~10575 | ~501 | ~12589 |
| refactoring | 4 | ~6921 | ~276 | ~8393 |
| databases | 2 | ~5342 | ~253 | ~4295 |
| academic | 2 | ~5249 | ~270 | ~10919 |
| design | 2 | ~5053 | ~148 | ~3673 |
| robotics | 1 | ~3452 | ~146 | ~3931 |
| messaging | 1 | ~3054 | ~82 | ~3913 |
| encoding | 1 | ~2490 | ~83 | ~2158 |

## By bundle

Catalog from `internal/config/catalog.toml`. `External` are `source = "official"` skills (e.g. `docx`, `xlsx`) that live outside this repo by design. `Missing` are `source = "local"` skills the bundle references that aren't in the local `skills/` tree.

| Bundle | Local | External | Missing | ~Body tkns (local) | ~Desc tkns (local) |
|---|---:|---:|---:|---:|---:|
| `global` | 18 | 0 | 0 | ~34230 | ~1370 |
| `docs` | 1 | 5 | 0 | ~883 | ~94 |
| `design` | 5 | 1 | 0 | ~16668 | ~554 |
| `go-grpc` | 5 | 0 | 0 | ~17013 | ~558 |
| `gin` | 5 | 0 | 0 | ~16825 | ~614 |
| `nethttp` | 5 | 0 | 0 | ~16791 | ~625 |
| `go-cli` | 3 | 0 | 0 | ~11070 | ~351 |
| `fastapi` | 5 | 0 | 0 | ~15616 | ~580 |
| `llm-app` | 4 | 0 | 0 | ~11789 | ~404 |
| `ros2` | 3 | 0 | 0 | ~9693 | ~359 |
| `python-grpc` | 5 | 0 | 0 | ~15363 | ~512 |
| `python-cli` | 3 | 0 | 0 | ~9420 | ~305 |
| `event-driven` | 2 | 0 | 0 | ~5544 | ~165 |
| `observability` | 2 | 0 | 0 | ~5302 | ~195 |
| `code-review` | 4 | 0 | 0 | ~8523 | ~360 |
| `android` | 2 | 0 | 4 | ~8081 | ~280 |
| `android-audit` | 0 | 0 | 7 | ~0 | ~0 |
| `backend` | 5 | 0 | 0 | ~15813 | ~575 |
| `connectrpc` | 5 | 0 | 0 | ~16944 | ~606 |
| `ts-web` | 4 | 0 | 0 | ~12164 | ~446 |
| `web-review` | 5 | 0 | 0 | ~10575 | ~651 |
| `static-site` | 4 | 0 | 0 | ~12452 | ~487 |
| `video` | 4 | 0 | 0 | ~10998 | ~537 |

## Per skill

| # | Skill | Category | Body bytes | ~Body tkns | ~Desc tkns | ~Stack tkns | ~Recipes tkns | ~Topic tkns |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `go-architect` | languages | 18118 | ~4530 | ~124 | ~707 | ~4967 | ~13321 |
| 2 | `react-architect` | frameworks | 16985 | ~4247 | ~101 | ~686 | ~1663 | ~762 |
| 3 | `kotlin-architect` | languages | 16827 | ~4207 | ~115 | ~617 | ~936 | ~550 |
| 4 | `ui-ux-architect` | frontend | 16172 | ~4043 | ~111 | ~741 | ~2280 | ~14419 |
| 5 | `android-architect` | frameworks | 15493 | ~3874 | ~165 | ~769 | ~1679 | ~2127 |
| 6 | `notebook-source-writer` | workflows | 14384 | ~3596 | ~140 | ~0 | ~2731 | ~2704 |
| 7 | `backend-performance-architect` | quality | 14347 | ~3587 | ~115 | ~0 | ~3986 | ~679 |
| 8 | `ci-cd-architect` | infra | 14090 | ~3523 | ~145 | ~715 | ~4160 | ~690 |
| 9 | `landing-page-designer` | frontend | 13899 | ~3487 | ~116 | ~325 | ~0 | ~3793 |
| 10 | `ros2-architect` | robotics | 13807 | ~3452 | ~146 | ~704 | ~2514 | ~713 |
| 11 | `nextjs-architect` | frameworks | 13686 | ~3422 | ~107 | ~598 | ~2095 | ~652 |
| 12 | `security-reviewer` | quality | 13624 | ~3406 | ~77 | ~0 | ~956 | ~786 |
| 13 | `sql-architect` | databases | 13561 | ~3391 | ~111 | ~378 | ~0 | ~2940 |
| 14 | `docker-architect` | infra | 13444 | ~3361 | ~135 | ~466 | ~1409 | ~1817 |
| 15 | `astro-architect` | frameworks | 13343 | ~3351 | ~153 | ~862 | ~4092 | ~771 |
| 16 | `latex-architect` | languages | 13343 | ~3336 | ~116 | ~407 | ~2138 | ~584 |
| 17 | `remotion-architect` | frameworks | 13227 | ~3307 | ~154 | ~386 | ~2792 | ~2649 |
| 18 | `grpc-architect` | protocols | 12961 | ~3241 | ~105 | ~687 | ~1296 | ~694 |
| 19 | `openui-architect` | frameworks | 12958 | ~3240 | ~106 | ~495 | ~2749 | ~768 |
| 20 | `rest-api-architect` | protocols | 12898 | ~3225 | ~136 | ~676 | ~0 | ~6283 |
| 21 | `secrets-architect` | infra | 12431 | ~3181 | ~150 | ~413 | ~0 | ~702 |
| 22 | `cli-tool-architect` | tooling | 12699 | ~3179 | ~92 | ~666 | ~2168 | ~650 |
| 23 | `connectrpc-architect` | protocols | 12686 | ~3172 | ~153 | ~984 | ~3132 | ~715 |
| 24 | `event-driven-architect` | messaging | 12198 | ~3054 | ~82 | ~612 | ~2720 | ~581 |
| 25 | `mcp-architect` | protocols | 12209 | ~3053 | ~134 | ~1617 | ~2905 | ~18317 |
| 26 | `app-reviewer` | quality | 11862 | ~2966 | ~153 | ~0 | ~2348 | ~7176 |
| 27 | `test-designer` | quality | 11708 | ~2927 | ~145 | ~0 | ~3020 | ~3003 |
| 28 | `hugo-architect` | frameworks | 11653 | ~2914 | ~106 | ~567 | ~1407 | ~545 |
| 29 | `python-architect` | languages | 11520 | ~2880 | ~78 | ~552 | ~420 | ~1894 |
| 30 | `observability-architect` | infra | 11312 | ~2846 | ~83 | ~653 | ~1387 | ~559 |
| 31 | `social-post-designer` | media | 11211 | ~2830 | ~119 | ~0 | ~0 | ~3004 |
| 32 | `jupyter-architect` | tooling | 11183 | ~2796 | ~137 | ~451 | ~2099 | ~527 |
| 33 | `hexagonal-architecture` | design | 11019 | ~2789 | ~71 | ~0 | ~1800 | ~509 |
| 34 | `rsk-guide` | meta | 10355 | ~2763 | ~87 | ~0 | ~0 | ~2923 |
| 35 | `fastapi-architect` | frameworks | 11035 | ~2759 | ~120 | ~560 | ~1765 | ~787 |
| 36 | `storybook-architect` | frameworks | 10874 | ~2757 | ~99 | ~494 | ~1902 | ~482 |
| 37 | `wails-architect` | frameworks | 10972 | ~2743 | ~117 | ~412 | ~4338 | ~749 |
| 38 | `token-economy` | meta | 10843 | ~2711 | ~72 | ~0 | ~2138 | ~3045 |
| 39 | `ml-paper-format` | academic | 10809 | ~2703 | ~121 | ~500 | ~1661 | ~576 |
| 40 | `motion-designer` | frontend | 10803 | ~2701 | ~121 | ~616 | ~2362 | ~2119 |
| 41 | `website-concept-designer` | frontend | 10799 | ~2700 | ~112 | ~0 | ~0 | ~1399 |
| 42 | `traefik-architect` | infra | 10795 | ~2699 | ~146 | ~288 | ~1463 | ~673 |
| 43 | `manim-architect` | frameworks | 10443 | ~2611 | ~135 | ~361 | ~3067 | ~3430 |
| 44 | `explainer-designer` | media | 10389 | ~2598 | ~124 | ~0 | ~2200 | ~2574 |
| 45 | `reveal-js-architect` | frameworks | 10257 | ~2565 | ~93 | ~223 | ~1285 | ~526 |
| 46 | `study-artifact-builder` | academic | 10184 | ~2546 | ~149 | ~0 | ~3600 | ~4582 |
| 47 | `code-design-refactor` | refactoring | 10054 | ~2514 | ~59 | ~0 | ~0 | ~716 |
| 48 | `protobuf-architect` | encoding | 9960 | ~2490 | ~83 | ~558 | ~1038 | ~562 |
| 49 | `narration-writer` | media | 9925 | ~2482 | ~124 | ~0 | ~1987 | ~2347 |
| 50 | `grafana-architect` | infra | 9824 | ~2456 | ~112 | ~623 | ~2139 | ~703 |
| 51 | `feature-planner` | workflows | 9171 | ~2361 | ~66 | ~0 | ~385 | ~452 |
| 52 | `performance-reviewer` | quality | 9416 | ~2354 | ~83 | ~0 | ~663 | ~1894 |
| 53 | `gin-architect` | frameworks | 9221 | ~2318 | ~108 | ~567 | ~1553 | ~612 |
| 54 | `nethttp-architect` | frameworks | 8973 | ~2284 | ~119 | ~563 | ~1980 | ~740 |
| 55 | `ddd-architect` | design | 9056 | ~2264 | ~77 | ~0 | ~0 | ~1364 |
| 56 | `demo-deck-designer` | media | 8946 | ~2237 | ~101 | ~0 | ~1814 | ~4254 |
| 57 | `docs-architect` | workflows | 8811 | ~2203 | ~152 | ~0 | ~0 | ~5913 |
| 58 | `mockup-kit` | frontend | 8712 | ~2178 | ~112 | ~255 | ~0 | ~2121 |
| 59 | `skill-builder` | meta | 8648 | ~2162 | ~79 | ~0 | ~2855 | ~599 |
| 60 | `brand-identity-designer` | media | 8501 | ~2126 | ~116 | ~0 | ~0 | ~2701 |
| 61 | `repo-tooling-architect` | tooling | 8344 | ~2086 | ~106 | ~1027 | ~1591 | ~4405 |
| 62 | `svg-designer` | media | 8157 | ~2043 | ~112 | ~0 | ~1466 | ~555 |
| 63 | `comment-hygiene` | quality | 7861 | ~1981 | ~114 | ~0 | ~1410 | ~493 |
| 64 | `postgres-scaling-architect` | databases | 7801 | ~1951 | ~142 | ~532 | ~0 | ~445 |
| 65 | `ai-ux-designer` | frontend | 7763 | ~1941 | ~94 | ~0 | ~0 | ~339 |
| 66 | `ide-ui-designer` | frontend | 7584 | ~1896 | ~92 | ~0 | ~0 | ~388 |
| 67 | `improve-codebase-architecture` | refactoring | 7435 | ~1859 | ~60 | ~0 | ~0 | ~4486 |
| 68 | `design-patterns` | refactoring | 7280 | ~1820 | ~64 | ~0 | ~0 | ~2713 |
| 69 | `typescript-architect` | languages | 6950 | ~1738 | ~139 | ~164 | ~1259 | ~457 |
| 70 | `app-planner` | frontend | 6864 | ~1716 | ~151 | ~0 | ~309 | ~300 |
| 71 | `seo-reviewer` | quality | 6496 | ~1624 | ~118 | ~0 | ~2643 | ~475 |
| 72 | `aeo-reviewer` | quality | 6318 | ~1580 | ~146 | ~0 | ~2676 | ~515 |
| 73 | `tdd` | workflows | 5830 | ~1519 | ~69 | ~0 | ~0 | ~2059 |
| 74 | `codebase-hygiene-reviewer` | quality | 5910 | ~1478 | ~89 | ~0 | ~1189 | ~477 |
| 75 | `notify-on-finish` | tooling | 5469 | ~1456 | ~135 | ~0 | ~0 | ~493 |
| 76 | `api-contract-reviewer` | quality | 5789 | ~1448 | ~109 | ~0 | ~1969 | ~753 |
| 77 | `adhd-mode` | meta | 5709 | ~1428 | ~75 | ~0 | ~0 | ~343 |
| 78 | `blast-radius-reviewer` | quality | 5259 | ~1315 | ~91 | ~0 | ~0 | ~379 |
| 79 | `demo-script-designer` | media | 4989 | ~1287 | ~95 | ~0 | ~0 | ~838 |
| 80 | `commit-author` | workflows | 4804 | ~1201 | ~81 | ~0 | ~0 | ~509 |
| 81 | `d2-architect` | tooling | 4388 | ~1097 | ~118 | ~137 | ~806 | ~472 |
| 82 | `guardrail-builder` | workflows | 4017 | ~1005 | ~77 | ~0 | ~0 | ~401 |
| 83 | `grill-with-docs` | workflows | 3941 | ~986 | ~63 | ~0 | ~0 | ~2232 |
| 84 | `unslop` | meta | 3531 | ~883 | ~94 | ~0 | ~0 | ~338 |
| 85 | `logic-cleaner` | refactoring | 2910 | ~728 | ~93 | ~0 | ~0 | ~478 |
| 86 | `caveman` | meta | 2511 | ~628 | ~94 | ~0 | ~0 | ~348 |

**Totals:** 862544 body bytes · ~216392 body tokens · ~9489 desc tokens · ~316394 side tokens

## Topic files

Side files in a skill directory other than `STACK.md` and `RECIPES.md` — typically topic-specific reference docs referenced by name from `SKILL.md` (e.g. `PAYLOADS.md`, `AUTH_PATTERNS.md`). These contribute to the `~Topic tkns` column above and are loaded only when the parent skill chooses to read them.

- `mcp-architect` (~18317 tokens total):
  - `RECIPES_GO.md` — ~5600 tokens
  - `SURFACES.md` — ~4040 tokens
  - `RECIPES_PY.md` — ~2583 tokens
  - `TRANSPORT.md` — ~1886 tokens
  - `MIGRATION_2026_07_28.md` — ~929 tokens
  - `AUTH.md` — ~801 tokens
  - `DIGEST.md` — ~709 tokens
  - `SECURITY.md` — ~667 tokens
  - `MCP_APPS.md` — ~593 tokens
  - `TESTING.md` — ~509 tokens
- `ui-ux-architect` (~14419 tokens total):
  - `PLATFORMS.md` — ~2911 tokens
  - `MOBILE.md` — ~2487 tokens
  - `LAYOUT.md` — ~2104 tokens
  - `FLOW.md` — ~1634 tokens
  - `AGENTIC_DESIGN.md` — ~1612 tokens
  - `VISUAL.md` — ~1526 tokens
  - `MOTION.md` — ~1390 tokens
  - `DIGEST.md` — ~755 tokens
- `go-architect` (~13321 tokens total):
  - `LAYOUTS.md` — ~8845 tokens
  - `TOOLING.md` — ~2172 tokens
  - `DB_AND_HTTP.md` — ~1630 tokens
  - `DIGEST.md` — ~674 tokens
- `app-reviewer` (~7176 tokens total):
  - `WEB_UI.md` — ~3349 tokens
  - `MOBILE.md` — ~3276 tokens
  - `DIGEST.md` — ~551 tokens
- `rest-api-architect` (~6283 tokens total):
  - `CONCURRENCY.md` — ~1323 tokens
  - `IDEMPOTENCY.md` — ~1201 tokens
  - `PAYLOADS.md` — ~848 tokens
  - `AUTH_PATTERNS.md` — ~803 tokens
  - `SPA_SERVING.md` — ~740 tokens
  - `STATUS_CODES.md` — ~730 tokens
  - `DIGEST.md` — ~638 tokens
- `docs-architect` (~5913 tokens total):
  - `BACKLOG.md` — ~2350 tokens
  - `MIGRATION.md` — ~1080 tokens
  - `TEMPLATES.md` — ~1054 tokens
  - `FRONTMATTER.md` — ~744 tokens
  - `DIGEST.md` — ~685 tokens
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
- `repo-tooling-architect` (~4405 tokens total):
  - `TASKFILE.md` — ~2617 tokens
  - `LINTERS.md` — ~1076 tokens
  - `DIGEST.md` — ~712 tokens
- `demo-deck-designer` (~4254 tokens total):
  - `LAYOUTS.md` — ~3734 tokens
  - `DIGEST.md` — ~520 tokens
- `landing-page-designer` (~3793 tokens total):
  - `REFERENCE.md` — ~2369 tokens
  - `DIGEST.md` — ~774 tokens
  - `ARCHETYPES.md` — ~650 tokens
- `manim-architect` (~3430 tokens total):
  - `TRAPS.md` — ~1727 tokens
  - `FRAMEWORK.md` — ~1061 tokens
  - `DIGEST.md` — ~642 tokens
- `token-economy` (~3045 tokens total):
  - `GUARDRAILS.md` — ~961 tokens
  - `DELEGATION.md` — ~818 tokens
  - `TOOLS.md` — ~656 tokens
  - `DIGEST.md` — ~610 tokens
- `social-post-designer` (~3004 tokens total):
  - `CHECKS.md` — ~1766 tokens
  - `DIGEST.md` — ~631 tokens
  - `RUBRIC.md` — ~607 tokens
- `test-designer` (~3003 tokens total):
  - `LANGUAGES.md` — ~1452 tokens
  - `AUDIT.md` — ~894 tokens
  - `DIGEST.md` — ~657 tokens
- `sql-architect` (~2940 tokens total):
  - `POSTGRES.md` — ~1687 tokens
  - `ENGINES.md` — ~640 tokens
  - `DIGEST.md` — ~613 tokens
- `rsk-guide` (~2923 tokens total):
  - `REFERENCE.md` — ~2250 tokens
  - `DIGEST.md` — ~673 tokens
- `design-patterns` (~2713 tokens total):
  - `PATTERNS.md` — ~2197 tokens
  - `DIGEST.md` — ~516 tokens
- `notebook-source-writer` (~2704 tokens total):
  - `VISUAL_STEERING.md` — ~2269 tokens
  - `DIGEST.md` — ~435 tokens
- `brand-identity-designer` (~2701 tokens total):
  - `LOGO_CHECKS.md` — ~2129 tokens
  - `DIGEST.md` — ~572 tokens
- `remotion-architect` (~2649 tokens total):
  - `EXPLAINERS.md` — ~1965 tokens
  - `DIGEST.md` — ~684 tokens
- `explainer-designer` (~2574 tokens total):
  - `VISUAL.md` — ~1212 tokens
  - `LEARNERS.md` — ~688 tokens
  - `DIGEST.md` — ~674 tokens
- `narration-writer` (~2347 tokens total):
  - `SPOKEN_FORM.md` — ~863 tokens
  - `DIGEST.md` — ~752 tokens
  - `CONVERSATIONAL.md` — ~732 tokens
- `grill-with-docs` (~2232 tokens total):
  - `CONTEXT_FORMAT.md` — ~874 tokens
  - `ADR_FORMAT.md` — ~841 tokens
  - `DIGEST.md` — ~517 tokens
- `android-architect` (~2127 tokens total):
  - `STORAGE.md` — ~1381 tokens
  - `DIGEST.md` — ~746 tokens
- `mockup-kit` (~2121 tokens total):
  - `WIREFRAMES.md` — ~1065 tokens
  - `LIFECYCLE.md` — ~611 tokens
  - `DIGEST.md` — ~445 tokens
- `motion-designer` (~2119 tokens total):
  - `PATTERNS.md` — ~1356 tokens
  - `DIGEST.md` — ~763 tokens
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
- `python-architect` (~1894 tokens total):
  - `TOOLING.md` — ~1410 tokens
  - `DIGEST.md` — ~484 tokens
- `docker-architect` (~1817 tokens total):
  - `CHECKLIST.md` — ~1164 tokens
  - `DIGEST.md` — ~653 tokens
- `website-concept-designer` (~1399 tokens total):
  - `REFERENCE.md` — ~747 tokens
  - `DIGEST.md` — ~652 tokens
- `ddd-architect` (~1364 tokens total):
  - `PATTERNS.md` — ~748 tokens
  - `DIGEST.md` — ~616 tokens
- `demo-script-designer` (~838 tokens total):
  - `DIGEST.md` — ~421 tokens
  - `REFERENCE.md` — ~417 tokens
- `fastapi-architect` (~787 tokens total):
  - `DIGEST.md` — ~787 tokens
- `security-reviewer` (~786 tokens total):
  - `DIGEST.md` — ~786 tokens
- `astro-architect` (~771 tokens total):
  - `DIGEST.md` — ~771 tokens
- `openui-architect` (~768 tokens total):
  - `DIGEST.md` — ~768 tokens
- `react-architect` (~762 tokens total):
  - `DIGEST.md` — ~762 tokens
- `api-contract-reviewer` (~753 tokens total):
  - `DIGEST.md` — ~753 tokens
- `wails-architect` (~749 tokens total):
  - `DIGEST.md` — ~749 tokens
- `nethttp-architect` (~740 tokens total):
  - `DIGEST.md` — ~740 tokens
- `code-design-refactor` (~716 tokens total):
  - `DIGEST.md` — ~461 tokens
  - `REFERENCE.md` — ~255 tokens
- `connectrpc-architect` (~715 tokens total):
  - `DIGEST.md` — ~715 tokens
- `ros2-architect` (~713 tokens total):
  - `DIGEST.md` — ~713 tokens
- `grafana-architect` (~703 tokens total):
  - `DIGEST.md` — ~703 tokens
- `secrets-architect` (~702 tokens total):
  - `DIGEST.md` — ~702 tokens
- `grpc-architect` (~694 tokens total):
  - `DIGEST.md` — ~694 tokens
- `ci-cd-architect` (~690 tokens total):
  - `DIGEST.md` — ~690 tokens
- `backend-performance-architect` (~679 tokens total):
  - `DIGEST.md` — ~679 tokens
- `traefik-architect` (~673 tokens total):
  - `DIGEST.md` — ~673 tokens
- `nextjs-architect` (~652 tokens total):
  - `DIGEST.md` — ~652 tokens
- `cli-tool-architect` (~650 tokens total):
  - `DIGEST.md` — ~650 tokens
- `gin-architect` (~612 tokens total):
  - `DIGEST.md` — ~612 tokens
- `skill-builder` (~599 tokens total):
  - `DIGEST.md` — ~599 tokens
- `latex-architect` (~584 tokens total):
  - `DIGEST.md` — ~584 tokens
- `event-driven-architect` (~581 tokens total):
  - `DIGEST.md` — ~581 tokens
- `ml-paper-format` (~576 tokens total):
  - `DIGEST.md` — ~576 tokens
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
- `postgres-scaling-architect` (~445 tokens total):
  - `DIGEST.md` — ~445 tokens
- `guardrail-builder` (~401 tokens total):
  - `DIGEST.md` — ~401 tokens
- `ide-ui-designer` (~388 tokens total):
  - `DIGEST.md` — ~388 tokens
- `blast-radius-reviewer` (~379 tokens total):
  - `DIGEST.md` — ~379 tokens
- `caveman` (~348 tokens total):
  - `DIGEST.md` — ~348 tokens
- `adhd-mode` (~343 tokens total):
  - `DIGEST.md` — ~343 tokens
- `ai-ux-designer` (~339 tokens total):
  - `DIGEST.md` — ~339 tokens
- `unslop` (~338 tokens total):
  - `DIGEST.md` — ~338 tokens
- `app-planner` (~300 tokens total):
  - `DIGEST.md` — ~300 tokens

## Skills to consider trimming

Body > 2500 tokens — consider moving examples to `RECIPES.md` or topic files:

- `go-architect` (~4530 body tokens)
- `react-architect` (~4247 body tokens)
- `kotlin-architect` (~4207 body tokens)
- `ui-ux-architect` (~4043 body tokens)
- `android-architect` (~3874 body tokens)
- `notebook-source-writer` (~3596 body tokens)
- `backend-performance-architect` (~3587 body tokens)
- `ci-cd-architect` (~3523 body tokens)
- `landing-page-designer` (~3487 body tokens)
- `ros2-architect` (~3452 body tokens)
- `nextjs-architect` (~3422 body tokens)
- `security-reviewer` (~3406 body tokens)
- `sql-architect` (~3391 body tokens)
- `docker-architect` (~3361 body tokens)
- `astro-architect` (~3351 body tokens)
- `latex-architect` (~3336 body tokens)
- `remotion-architect` (~3307 body tokens)
- `grpc-architect` (~3241 body tokens)
- `openui-architect` (~3240 body tokens)
- `rest-api-architect` (~3225 body tokens)
- `secrets-architect` (~3181 body tokens)
- `cli-tool-architect` (~3179 body tokens)
- `connectrpc-architect` (~3172 body tokens)
- `event-driven-architect` (~3054 body tokens)
- `mcp-architect` (~3053 body tokens)
- `app-reviewer` (~2966 body tokens)
- `test-designer` (~2927 body tokens)
- `hugo-architect` (~2914 body tokens)
- `python-architect` (~2880 body tokens)
- `observability-architect` (~2846 body tokens)
- `social-post-designer` (~2830 body tokens)
- `jupyter-architect` (~2796 body tokens)
- `hexagonal-architecture` (~2789 body tokens)
- `rsk-guide` (~2763 body tokens)
- `fastapi-architect` (~2759 body tokens)
- `storybook-architect` (~2757 body tokens)
- `wails-architect` (~2743 body tokens)
- `token-economy` (~2711 body tokens)
- `ml-paper-format` (~2703 body tokens)
- `motion-designer` (~2701 body tokens)
- `website-concept-designer` (~2700 body tokens)
- `traefik-architect` (~2699 body tokens)
- `manim-architect` (~2611 body tokens)
- `explainer-designer` (~2598 body tokens)
- `reveal-js-architect` (~2565 body tokens)
- `study-artifact-builder` (~2546 body tokens)
- `code-design-refactor` (~2514 body tokens)

Heaviest 10 descriptions — each desc token is paid every turn for any session that installs the skill:

- `android-architect` (~165 desc tokens)
- `remotion-architect` (~154 desc tokens)
- `astro-architect` (~153 desc tokens)
- `connectrpc-architect` (~153 desc tokens)
- `app-reviewer` (~153 desc tokens)
- `docs-architect` (~152 desc tokens)
- `app-planner` (~151 desc tokens)
- `secrets-architect` (~150 desc tokens)
- `study-artifact-builder` (~149 desc tokens)
- `ros2-architect` (~146 desc tokens)

## Notes

- **Body tokens** cost only when the skill is invoked in a session.
- **Description tokens** cost every turn for any session that has the skill installed. The cost depends on which bundles are installed, not on the corpus total.
- Side files (`STACK.md`, `RECIPES.md`, topic files) are never auto-loaded; they cost 0 per turn.
- For exact counts: run each file through [`tiktoken`](https://github.com/openai/tiktoken) with `cl100k_base`.
