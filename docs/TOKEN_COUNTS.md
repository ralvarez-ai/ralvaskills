---
status: active
project: ralvaskills
date: 2026-12-18
related: []
---

# SKILL.md Token Estimates

> Auto-generated. **Do not edit by hand.** Run `task tokens` to refresh.
>
> Estimate: ~4 bytes/token for bodies, ~3 bytes/token for descriptions (Claude tokenizer). Actual range ±15%.

_Last updated: 2026-12-18 · 74 skills · 15 bundles_

## Load model

Description tokens hit **every turn** for installed skills. Body tokens are paid only when a skill is actually invoked. Side files are never auto-loaded.

| What | When loaded | Estimated tokens |
|---|---|---:|
| All `SKILL.md` bodies | Only when invoked | ~185188 |
| All side files (`STACK` + `RECIPES` + topic files) | On-demand only | ~215293 |
| All `description:` fields (every skill) | Every turn, if all installed | ~8728 |

## Session profiles

Budgets: **global ≤ 1500** desc tokens (paid by every project), **session ≤ 2200** desc tokens (global + one project bundle). Status: `ok` < 90% · `warn` ≥ 90% · `OVER` ≥ 100%.

**Global baseline** (`rsk install global --global`): 18 skills · ~1432 / 1500 desc tokens every turn (`warn`) · ~33743 body tokens if all invoked.

Per-project bundle additions on top of the global baseline:

| Bundle | Skills | + Desc tkns / turn | Session total | Budget | Status |
|---|---:|---:|---:|---:|---:|
| `docs` *(+5 external)* | 1 | +94 | ~1526 | 2200 | `ok` |
| `observability` | 2 | +150 | ~1582 | 2200 | `ok` |
| `event-driven` | 2 | +165 | ~1597 | 2200 | `ok` |
| `python-cli` | 3 | +305 | ~1737 | 2200 | `ok` |
| `ros2` | 3 | +318 | ~1750 | 2200 | `ok` |
| `design` *(+1 external)* | 3 | +344 | ~1776 | 2200 | `ok` |
| `code-review` | 4 | +360 | ~1792 | 2200 | `ok` |
| `llm-app` *(+2 missing)* | 4 | +404 | ~1836 | 2200 | `ok` |
| `go-cli` | 3 | +460 | ~1892 | 2200 | `ok` |
| `python-grpc` | 5 | +490 | ~1922 | 2200 | `ok` |
| `fastapi` | 5 | +558 | ~1990 | 2200 | `warn` |
| `go-grpc` | 5 | +645 | ~2077 | 2200 | `warn` |
| `gin` | 5 | +701 | ~2133 | 2200 | `warn` |
| `nethttp` | 5 | +712 | ~2144 | 2200 | `warn` |

## Personal / unbundled skills

These skills are not part of any bundle. They are installed individually with `rsk install <name> --include personal` and their desc tokens are only paid when explicitly installed.

| Skill | Category | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---|---:|---:|---:|
| `mcp-architect` | protocols | ~8993 | ~300 | ~13671 |
| `manim-architect` | frameworks | ~2555 | ~260 | ~6543 |
| `explainer-designer` | frontend | ~2638 | ~244 | ~4291 |
| `backend-performance-architect` | quality | ~3393 | ~202 | ~3492 |
| `mockup-architect` | frontend | ~2430 | ~184 | ~827 |
| `narration-writer` | frontend | ~3148 | ~167 | ~3267 |
| `landing-page-designer` | frontend | ~3117 | ~165 | ~1645 |
| `remotion-architect` | frameworks | ~3310 | ~154 | ~5428 |
| `connectrpc-architect` | protocols | ~3028 | ~153 | ~3822 |
| `docs-architect` | workflows | ~2005 | ~152 | ~5789 |
| `study-artifact-builder` | academic | ~2546 | ~149 | ~7193 |
| `app-planner` | frontend | ~1313 | ~147 | ~443 |
| `traefik-architect` | infra | ~2166 | ~146 | ~1780 |
| `ci-cd-architect` | infra | ~3061 | ~145 | ~4739 |
| `test-designer` | quality | ~3982 | ~145 | ~3968 |
| `notebook-source-writer` | workflows | ~4514 | ~140 | ~5150 |
| `app-reviewer` | quality | ~1954 | ~138 | ~2554 |
| `jupyter-architect` | tooling | ~2552 | ~137 | ~2502 |
| `notify-on-finish` | tooling | ~1443 | ~135 | ~488 |
| `secrets-architect` | infra | ~2550 | ~131 | ~558 |
| `astro-architect` | frameworks | ~3040 | ~131 | ~4554 |
| `website-concept-designer` | frontend | ~2278 | ~130 | ~1197 |
| `typescript-architect` | languages | ~1105 | ~124 | ~457 |
| `ml-paper-format` | academic | ~2537 | ~121 | ~2280 |
| `wails-architect` | frameworks | ~2481 | ~117 | ~4669 |
| `latex-architect` | languages | ~3009 | ~115 | ~2790 |
| `comment-hygiene` | quality | ~1922 | ~114 | ~1903 |
| `hugo-architect` | frameworks | ~2695 | ~106 | ~1907 |
| `openui-architect` | frameworks | ~3242 | ~106 | ~3701 |
| `kotlin-architect` | languages | ~3698 | ~104 | ~1099 |
| `demo-deck-designer` | frontend | ~2221 | ~101 | ~6015 |
| `demo-script-designer` | frontend | ~937 | ~95 | ~793 |
| `reveal-js-architect` | frameworks | ~2443 | ~93 | ~1803 |
| `codebase-hygiene-reviewer` | quality | ~1184 | ~89 | ~1459 |

## By category

| Category | Skills | ~Body tkns | ~Desc tkns | ~Side tkns |
|---|---:|---:|---:|---:|
| frameworks | 12 | ~31687 | ~1522 | ~41238 |
| frontend | 9 | ~21038 | ~1369 | ~30795 |
| quality | 9 | ~20310 | ~1048 | ~17822 |
| languages | 5 | ~19299 | ~654 | ~18982 |
| protocols | 4 | ~17832 | ~694 | ~25066 |
| infra | 6 | ~14804 | ~707 | ~14655 |
| workflows | 7 | ~12254 | ~679 | ~15979 |
| tooling | 4 | ~11782 | ~541 | ~11759 |
| meta | 6 | ~10777 | ~461 | ~9011 |
| refactoring | 4 | ~6600 | ~276 | ~8092 |
| academic | 2 | ~5083 | ~270 | ~9473 |
| design | 2 | ~4340 | ~148 | ~2461 |
| messaging | 1 | ~2749 | ~82 | ~3243 |
| robotics | 1 | ~2685 | ~105 | ~2883 |
| databases | 1 | ~2138 | ~89 | ~1893 |
| encoding | 1 | ~1810 | ~83 | ~1941 |

## By bundle

Catalog from `internal/config/catalog.toml`. `External` are `source = "official"` skills (e.g. `docx`, `xlsx`) that live outside this repo by design. `Missing` are `source = "local"` skills the bundle references that aren't in the local `skills/` tree.

| Bundle | Local | External | Missing | ~Body tkns (local) | ~Desc tkns (local) |
|---|---:|---:|---:|---:|---:|
| `global` | 18 | 0 | 0 | ~33743 | ~1432 |
| `docs` | 1 | 5 | 0 | ~780 | ~94 |
| `design` | 3 | 1 | 0 | ~9412 | ~344 |
| `go-grpc` | 5 | 0 | 0 | ~17151 | ~645 |
| `gin` | 5 | 0 | 0 | ~17955 | ~701 |
| `nethttp` | 5 | 0 | 0 | ~18174 | ~712 |
| `go-cli` | 3 | 0 | 0 | ~13531 | ~460 |
| `fastapi` | 5 | 0 | 0 | ~13775 | ~558 |
| `llm-app` | 4 | 0 | 2 | ~10676 | ~404 |
| `ros2` | 3 | 0 | 0 | ~9096 | ~318 |
| `python-grpc` | 5 | 0 | 0 | ~12804 | ~490 |
| `python-cli` | 3 | 0 | 0 | ~9184 | ~305 |
| `event-driven` | 2 | 0 | 0 | ~4559 | ~165 |
| `observability` | 2 | 0 | 0 | ~4186 | ~150 |
| `code-review` | 4 | 0 | 0 | ~7875 | ~360 |

## Per skill

| # | Skill | Category | Body bytes | ~Body tkns | ~Desc tkns | ~Stack tkns | ~Recipes tkns | ~Topic tkns |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 1 | `mcp-architect` | protocols | 35971 | ~8993 | ~300 | ~1586 | ~11108 | ~977 |
| 2 | `go-architect` | languages | 31666 | ~7917 | ~233 | ~630 | ~4455 | ~7992 |
| 3 | `repo-tooling-architect` | tooling | 19788 | ~5014 | ~177 | ~908 | ~1849 | ~3473 |
| 4 | `notebook-source-writer` | workflows | 18056 | ~4514 | ~140 | ~0 | ~4208 | ~942 |
| 5 | `test-designer` | quality | 15925 | ~3982 | ~145 | ~0 | ~1893 | ~2075 |
| 6 | `kotlin-architect` | languages | 14791 | ~3698 | ~104 | ~440 | ~0 | ~659 |
| 7 | `python-architect` | languages | 14280 | ~3570 | ~78 | ~536 | ~203 | ~820 |
| 8 | `backend-performance-architect` | quality | 13570 | ~3393 | ~202 | ~0 | ~2742 | ~750 |
| 9 | `rest-api-architect` | protocols | 13464 | ~3366 | ~136 | ~632 | ~0 | ~4829 |
| 10 | `react-architect` | frameworks | 13298 | ~3325 | ~101 | ~490 | ~1421 | ~608 |
| 11 | `remotion-architect` | frameworks | 13239 | ~3310 | ~154 | ~386 | ~2588 | ~2454 |
| 12 | `openui-architect` | frameworks | 12826 | ~3242 | ~106 | ~495 | ~2425 | ~781 |
| 13 | `token-economy` | meta | 12693 | ~3174 | ~72 | ~0 | ~2032 | ~2192 |
| 14 | `narration-writer` | frontend | 12592 | ~3148 | ~167 | ~0 | ~1881 | ~1386 |
| 15 | `nextjs-architect` | frameworks | 12523 | ~3131 | ~107 | ~443 | ~1833 | ~583 |
| 16 | `landing-page-designer` | frontend | 12419 | ~3117 | ~165 | ~0 | ~0 | ~1645 |
| 17 | `ci-cd-architect` | infra | 12241 | ~3061 | ~145 | ~699 | ~3511 | ~529 |
| 18 | `astro-architect` | frameworks | 12101 | ~3040 | ~131 | ~676 | ~3290 | ~588 |
| 19 | `connectrpc-architect` | protocols | 12110 | ~3028 | ~153 | ~852 | ~2418 | ~552 |
| 20 | `latex-architect` | languages | 12035 | ~3009 | ~115 | ~407 | ~1837 | ~546 |
| 21 | `rsk-guide` | meta | 11134 | ~2966 | ~70 | ~0 | ~0 | ~738 |
| 22 | `ui-ux-architect` | frontend | 11824 | ~2956 | ~136 | ~499 | ~1397 | ~10421 |
| 23 | `docker-architect` | infra | 11361 | ~2841 | ~135 | ~433 | ~1041 | ~1862 |
| 24 | `cli-tool-architect` | tooling | 11073 | ~2773 | ~92 | ~587 | ~1429 | ~523 |
| 25 | `event-driven-architect` | messaging | 10975 | ~2749 | ~82 | ~590 | ~2136 | ~517 |
| 26 | `hugo-architect` | frameworks | 10777 | ~2695 | ~106 | ~476 | ~971 | ~460 |
| 27 | `ros2-architect` | robotics | 10738 | ~2685 | ~105 | ~653 | ~1707 | ~523 |
| 28 | `explainer-designer` | frontend | 10552 | ~2638 | ~244 | ~0 | ~1767 | ~2524 |
| 29 | `api-contract-reviewer` | quality | 10059 | ~2575 | ~109 | ~0 | ~0 | ~617 |
| 30 | `manim-architect` | frameworks | 10220 | ~2555 | ~260 | ~361 | ~2768 | ~3414 |
| 31 | `jupyter-architect` | tooling | 10208 | ~2552 | ~137 | ~394 | ~1640 | ~468 |
| 32 | `secrets-architect` | infra | 9916 | ~2550 | ~131 | ~0 | ~0 | ~558 |
| 33 | `study-artifact-builder` | academic | 10184 | ~2546 | ~149 | ~0 | ~2611 | ~4582 |
| 34 | `ml-paper-format` | academic | 10148 | ~2537 | ~121 | ~471 | ~1298 | ~511 |
| 35 | `observability-architect` | infra | 9975 | ~2511 | ~74 | ~622 | ~869 | ~498 |
| 36 | `wails-architect` | frameworks | 9923 | ~2481 | ~117 | ~412 | ~3508 | ~749 |
| 37 | `grpc-architect` | protocols | 9780 | ~2445 | ~105 | ~597 | ~863 | ~652 |
| 38 | `reveal-js-architect` | frameworks | 9771 | ~2443 | ~93 | ~223 | ~1054 | ~526 |
| 39 | `mockup-architect` | frontend | 9432 | ~2430 | ~184 | ~0 | ~0 | ~827 |
| 40 | `hexagonal-architecture` | design | 9484 | ~2405 | ~71 | ~0 | ~764 | ~420 |
| 41 | `code-design-refactor` | refactoring | 9574 | ~2394 | ~59 | ~0 | ~0 | ~582 |
| 42 | `website-concept-designer` | frontend | 9111 | ~2278 | ~130 | ~0 | ~0 | ~1197 |
| 43 | `demo-deck-designer` | frontend | 8881 | ~2221 | ~101 | ~0 | ~1767 | ~4248 |
| 44 | `feature-planner` | workflows | 8612 | ~2221 | ~66 | ~0 | ~198 | ~394 |
| 45 | `traefik-architect` | infra | 8664 | ~2166 | ~146 | ~288 | ~978 | ~514 |
| 46 | `performance-reviewer` | quality | 8632 | ~2158 | ~83 | ~0 | ~608 | ~1815 |
| 47 | `sql-architect` | databases | 8552 | ~2138 | ~89 | ~371 | ~0 | ~1522 |
| 48 | `security-reviewer` | quality | 8225 | ~2057 | ~77 | ~0 | ~535 | ~544 |
| 49 | `docs-architect` | workflows | 8018 | ~2005 | ~152 | ~0 | ~0 | ~5789 |
| 50 | `skill-builder` | meta | 7984 | ~1996 | ~79 | ~0 | ~2658 | ~492 |
| 51 | `app-reviewer` | quality | 7815 | ~1954 | ~138 | ~0 | ~2225 | ~329 |
| 52 | `ddd-architect` | design | 7740 | ~1935 | ~77 | ~0 | ~0 | ~1277 |
| 53 | `comment-hygiene` | quality | 7625 | ~1922 | ~114 | ~0 | ~1410 | ~493 |
| 54 | `nethttp-architect` | frameworks | 7519 | ~1912 | ~119 | ~478 | ~1606 | ~613 |
| 55 | `fastapi-architect` | frameworks | 7437 | ~1860 | ~120 | ~496 | ~1014 | ~695 |
| 56 | `design-patterns` | refactoring | 7278 | ~1820 | ~64 | ~0 | ~0 | ~2638 |
| 57 | `protobuf-architect` | encoding | 7237 | ~1810 | ~83 | ~550 | ~912 | ~479 |
| 58 | `improve-codebase-architecture` | refactoring | 7204 | ~1801 | ~60 | ~0 | ~0 | ~4467 |
| 59 | `gin-architect` | frameworks | 6719 | ~1693 | ~108 | ~495 | ~1264 | ~594 |
| 60 | `grafana-architect` | infra | 6699 | ~1675 | ~76 | ~484 | ~1147 | ~622 |
| 61 | `notify-on-finish` | tooling | 5412 | ~1443 | ~135 | ~0 | ~0 | ~488 |
| 62 | `adhd-mode` | meta | 5613 | ~1404 | ~75 | ~0 | ~0 | ~343 |
| 63 | `app-planner` | frontend | 5252 | ~1313 | ~147 | ~0 | ~202 | ~241 |
| 64 | `codebase-hygiene-reviewer` | quality | 4733 | ~1184 | ~89 | ~0 | ~1031 | ~428 |
| 65 | `typescript-architect` | languages | 4418 | ~1105 | ~124 | ~160 | ~0 | ~297 |
| 66 | `blast-radius-reviewer` | quality | 4337 | ~1085 | ~91 | ~0 | ~0 | ~327 |
| 67 | `tdd` | workflows | 4205 | ~1082 | ~69 | ~0 | ~0 | ~1781 |
| 68 | `demo-script-designer` | frontend | 3627 | ~937 | ~95 | ~0 | ~0 | ~793 |
| 69 | `commit-author` | workflows | 3566 | ~892 | ~81 | ~0 | ~0 | ~409 |
| 70 | `unslop` | meta | 3119 | ~780 | ~94 | ~0 | ~0 | ~284 |
| 71 | `grill-with-docs` | workflows | 3104 | ~776 | ~63 | ~0 | ~0 | ~1947 |
| 72 | `guardrail-builder` | workflows | 3056 | ~764 | ~108 | ~0 | ~0 | ~311 |
| 73 | `logic-cleaner` | refactoring | 2340 | ~585 | ~93 | ~0 | ~0 | ~405 |
| 74 | `caveman` | meta | 1825 | ~457 | ~71 | ~0 | ~0 | ~272 |

**Totals:** 737255 body bytes · ~185188 body tokens · ~8728 desc tokens · ~215293 side tokens

## Topic files

Side files in a skill directory other than `STACK.md` and `RECIPES.md` — typically topic-specific reference docs referenced by name from `SKILL.md` (e.g. `PAYLOADS.md`, `AUTH_PATTERNS.md`). These contribute to the `~Topic tkns` column above and are loaded only when the parent skill chooses to read them.

- `ui-ux-architect` (~10421 tokens total):
  - `PLATFORMS.md` — ~2454 tokens
  - `AGENTIC_DESIGN.md` — ~1618 tokens
  - `LAYOUT.md` — ~1569 tokens
  - `FLOW.md` — ~1376 tokens
  - `MOTION.md` — ~1253 tokens
  - `VISUAL.md` — ~1210 tokens
  - `DIGEST.md` — ~941 tokens
- `go-architect` (~7992 tokens total):
  - `LAYOUTS.md` — ~7142 tokens
  - `DIGEST.md` — ~850 tokens
- `docs-architect` (~5789 tokens total):
  - `BACKLOG.md` — ~2308 tokens
  - `MIGRATION.md` — ~1080 tokens
  - `TEMPLATES.md` — ~1054 tokens
  - `FRONTMATTER.md` — ~741 tokens
  - `DIGEST.md` — ~606 tokens
- `rest-api-architect` (~4829 tokens total):
  - `CONCURRENCY.md` — ~1052 tokens
  - `IDEMPOTENCY.md` — ~864 tokens
  - `PAYLOADS.md` — ~785 tokens
  - `AUTH_PATTERNS.md` — ~764 tokens
  - `DIGEST.md` — ~705 tokens
  - `STATUS_CODES.md` — ~659 tokens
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
- `repo-tooling-architect` (~3473 tokens total):
  - `TASKFILE.md` — ~2384 tokens
  - `DIGEST.md` — ~1089 tokens
- `manim-architect` (~3414 tokens total):
  - `TRAPS.md` — ~1724 tokens
  - `FRAMEWORK.md` — ~1061 tokens
  - `DIGEST.md` — ~629 tokens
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
- `test-designer` (~2075 tokens total):
  - `LANGUAGES.md` — ~1452 tokens
  - `DIGEST.md` — ~623 tokens
- `grill-with-docs` (~1947 tokens total):
  - `CONTEXT_FORMAT.md` — ~853 tokens
  - `ADR_FORMAT.md` — ~686 tokens
  - `DIGEST.md` — ~408 tokens
- `docker-architect` (~1862 tokens total):
  - `CHECKLIST.md` — ~1072 tokens
  - `DIGEST.md` — ~790 tokens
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
- `landing-page-designer` (~1645 tokens total):
  - `REFERENCE.md` — ~941 tokens
  - `DIGEST.md` — ~704 tokens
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
- `mcp-architect` (~977 tokens total):
  - `DIGEST.md` — ~977 tokens
- `notebook-source-writer` (~942 tokens total):
  - `DIGEST.md` — ~942 tokens
- `mockup-architect` (~827 tokens total):
  - `DIGEST.md` — ~827 tokens
- `python-architect` (~820 tokens total):
  - `DIGEST.md` — ~820 tokens
- `demo-script-designer` (~793 tokens total):
  - `REFERENCE.md` — ~417 tokens
  - `DIGEST.md` — ~376 tokens
- `openui-architect` (~781 tokens total):
  - `DIGEST.md` — ~781 tokens
- `backend-performance-architect` (~750 tokens total):
  - `DIGEST.md` — ~750 tokens
- `wails-architect` (~749 tokens total):
  - `DIGEST.md` — ~749 tokens
- `rsk-guide` (~738 tokens total):
  - `DIGEST.md` — ~496 tokens
  - `REFERENCE.md` — ~242 tokens
- `fastapi-architect` (~695 tokens total):
  - `DIGEST.md` — ~695 tokens
- `kotlin-architect` (~659 tokens total):
  - `DIGEST.md` — ~659 tokens
- `grpc-architect` (~652 tokens total):
  - `DIGEST.md` — ~652 tokens
- `grafana-architect` (~622 tokens total):
  - `DIGEST.md` — ~622 tokens
- `api-contract-reviewer` (~617 tokens total):
  - `DIGEST.md` — ~617 tokens
- `nethttp-architect` (~613 tokens total):
  - `DIGEST.md` — ~613 tokens
- `react-architect` (~608 tokens total):
  - `DIGEST.md` — ~608 tokens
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
- `ros2-architect` (~523 tokens total):
  - `DIGEST.md` — ~523 tokens
- `cli-tool-architect` (~523 tokens total):
  - `DIGEST.md` — ~523 tokens
- `event-driven-architect` (~517 tokens total):
  - `DIGEST.md` — ~517 tokens
- `traefik-architect` (~514 tokens total):
  - `DIGEST.md` — ~514 tokens
- `ml-paper-format` (~511 tokens total):
  - `DIGEST.md` — ~511 tokens
- `observability-architect` (~498 tokens total):
  - `DIGEST.md` — ~498 tokens
- `comment-hygiene` (~493 tokens total):
  - `DIGEST.md` — ~493 tokens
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
- `app-reviewer` (~329 tokens total):
  - `DIGEST.md` — ~329 tokens
- `blast-radius-reviewer` (~327 tokens total):
  - `DIGEST.md` — ~327 tokens
- `guardrail-builder` (~311 tokens total):
  - `DIGEST.md` — ~311 tokens
- `typescript-architect` (~297 tokens total):
  - `DIGEST.md` — ~297 tokens
- `unslop` (~284 tokens total):
  - `DIGEST.md` — ~284 tokens
- `caveman` (~272 tokens total):
  - `DIGEST.md` — ~272 tokens
- `app-planner` (~241 tokens total):
  - `DIGEST.md` — ~241 tokens

## Skills to consider trimming

Body > 2500 tokens — consider moving examples to `RECIPES.md` or topic files:

- `mcp-architect` (~8993 body tokens)
- `go-architect` (~7917 body tokens)
- `repo-tooling-architect` (~5014 body tokens)
- `notebook-source-writer` (~4514 body tokens)
- `test-designer` (~3982 body tokens)
- `kotlin-architect` (~3698 body tokens)
- `python-architect` (~3570 body tokens)
- `backend-performance-architect` (~3393 body tokens)
- `rest-api-architect` (~3366 body tokens)
- `react-architect` (~3325 body tokens)
- `remotion-architect` (~3310 body tokens)
- `openui-architect` (~3242 body tokens)
- `token-economy` (~3174 body tokens)
- `narration-writer` (~3148 body tokens)
- `nextjs-architect` (~3131 body tokens)
- `landing-page-designer` (~3117 body tokens)
- `ci-cd-architect` (~3061 body tokens)
- `astro-architect` (~3040 body tokens)
- `connectrpc-architect` (~3028 body tokens)
- `latex-architect` (~3009 body tokens)
- `rsk-guide` (~2966 body tokens)
- `ui-ux-architect` (~2956 body tokens)
- `docker-architect` (~2841 body tokens)
- `cli-tool-architect` (~2773 body tokens)
- `event-driven-architect` (~2749 body tokens)
- `hugo-architect` (~2695 body tokens)
- `ros2-architect` (~2685 body tokens)
- `explainer-designer` (~2638 body tokens)
- `api-contract-reviewer` (~2575 body tokens)
- `manim-architect` (~2555 body tokens)
- `jupyter-architect` (~2552 body tokens)
- `secrets-architect` (~2550 body tokens)
- `study-artifact-builder` (~2546 body tokens)
- `ml-paper-format` (~2537 body tokens)
- `observability-architect` (~2511 body tokens)

Heaviest 10 descriptions — each desc token is paid every turn for any session that installs the skill:

- `mcp-architect` (~300 desc tokens)
- `manim-architect` (~260 desc tokens)
- `explainer-designer` (~244 desc tokens)
- `go-architect` (~233 desc tokens)
- `backend-performance-architect` (~202 desc tokens)
- `mockup-architect` (~184 desc tokens)
- `repo-tooling-architect` (~177 desc tokens)
- `narration-writer` (~167 desc tokens)
- `landing-page-designer` (~165 desc tokens)
- `remotion-architect` (~154 desc tokens)

## Notes

- **Body tokens** cost only when the skill is invoked in a session.
- **Description tokens** cost every turn for any session that has the skill installed. The cost depends on which bundles are installed, not on the corpus total.
- Side files (`STACK.md`, `RECIPES.md`, topic files) are never auto-loaded; they cost 0 per turn.
- For exact counts: run each file through [`tiktoken`](https://github.com/openai/tiktoken) with `cl100k_base`.
