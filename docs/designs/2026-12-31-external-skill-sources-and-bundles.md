---
status: draft
project: ralvaskills
date: 2026-12-31
related:
    - adr/0003-source-chain-and-reference-grammar.md
    - designs/2026-11-21-private-and-remote-skill-sources.md
    - plans/2026-11-21-source-chain-phase-1.md
    - backlog/pending/g1zk6n-follow-ups-found-while-building-step-1f.md
---

# External skill sources, qualified bundles, and mobile signals

How `rsk` integrates upstream vendor skill repositories — starting with `github.com/android/skills` — on top of the Phase 1 source chain without forking upstream skills, widening built-in trust, or bypassing the terminal-only trust gate.

## Approach

[ADR 0003](../adr/0003-source-chain-and-reference-grammar.md) already gives `rsk` a hardened git transport (`internal/source/git.go`), per-machine source declarations (`~/.config/rsk/sources.json`), a TTY-only trust gate (`rsk source trust`), lock v2 provenance (`commit`, `tree`, `path`), and `rsk source scan`.

External vendor repositories join as **declared git sources**, never as forks in `skills/` and never as hardcoded built-ins alongside `@anthropics/skills`:

1. **No forking into `skills/`.** Pushing `main` auto-publishes `skills/**` to the registry; mirroring ~50 fast-moving upstream skills creates drift and duplicate maintenance.
2. **No new hardcoded built-ins.** Every extra built-in bypasses explicit trust and widens the fail-closed bare-name lookup domain.
3. **Unpinned by default for upstream skills.** House standards (`android-architect`, `kotlin-architect`) stay pinned in `.rsk/SKILLS.md`. Task-specific upstream skills (`r8-analyzer`, `anr-audit-and-fix`, `bitmap-memory-analyzer`, `edge-to-edge`, `android-intent-security`, `android-permissions-security`, `android-jni-security`) load on demand from their frontmatter description so always-on context stays within budget.
4. **One installer.** Do not mix `android skills add` with `rsk` inside the same project; `rsk` owns the lock, symlinks, and adapter config.
5. **Scan before trusting.** Run `rsk source scan @owner/repo` first to inspect clashes (`ErrDuplicate`), symlinks/submodules, and frontmatter issues before trusting or pinning.

## Components and interfaces

### 1. Qualified source refs in bundles (`internal/config`, `internal/install`, `internal/resolve`)

- `config.SkillRef.Source` keeps its `skill.Source` type, while `config.LoadCatalog` / `mustParseEmbedded` decode TOML source strings with `skill.SourceFromIdentity` instead of `skill.ParseSource`. `skill.Source.UnmarshalText` stays strict so v1 lock/wire parsing does not change.
- `internal/install.sourceForRef` routes a declared source (`src.IsDeclared()`) to `chain.ByID(string(src))`. When the source is not declared on the machine, the bundle warning gives the exact `rsk source add <id>` and `rsk source trust <id>` commands; when declared but untrusted or unreachable, resolution fails closed with the existing gate error.
- `internal/resolve.Reference` emits `skill.Ref{Source, Name}.String()` for bundle members from a declared source so `rsk resolve` prints `@owner/repo/name`.
- `internal/config/catalog.toml` stays free of unverified upstream member names until `rsk source scan @android/skills` runs on a connected machine.

### 2. Mobile stack signals and read-only source hints (`internal/mcp`)

- Add two `SignalKind` constants in `internal/mcp/profile.go`:
  - `language:kotlin` (`*.kt`, `*.kts`, `build.gradle.kts`, `settings.gradle.kts`) → proposes `kotlin-architect`.
  - `framework:android` (`AndroidManifest.xml`, or `com.android.application` / `com.android.library` in `build.gradle.kts` / `libs.versions.toml`) → proposes `android-architect`, `kotlin-architect`.
- Add `SuggestedSources []SuggestedSource` (`id`, `reason`, `add_command`) to `ProjectProfileOut`. Detection stays strictly read-only and local: it suggests `@android/skills` (`rsk source add @android/skills`) when `framework:android` matches and `@android/skills` is not already in `out.Sources`. It never registers or contacts a source.

### 3. External repository tiers

| Tier | Repository | Role |
|---|---|---|
| **1 (integrate as needed)** | `android/skills` (`@android/skills`) | Diagnostic, migration, security, Play Billing, edge-to-edge, Wear, XR, and profiler playbooks alongside `android-architect`. |
| **1** | `Kotlin/kotlin-agent-skills` (`@kotlin/kotlin-agent-skills`) | KMP, Gradle tooling, coroutines, and backend Kotlin companions to `kotlin-architect`. |
| **1** | `remotion-dev/skills` (`@remotion-dev/skills`) | Official companion to `remotion-architect`. |
| **1** | `microsoft/playwright-cli` (`@microsoft/playwright-cli`) | Browser automation and test execution companion to `app-reviewer`. |
| **2 (stack-dependent)** | `getsentry/skills` | Review, security, and error-tracking skills (`skill-scanner` is useful before trusting third-party repos; GlitchTip is Sentry-wire-compatible). |
| **2** | `vercel-labs/agent-skills` | Selective unpinned audit companions for `nextjs-architect` / `react-architect`. |
| **2** | `supabase/agent-skills` | Postgres tuning cross-check alongside `sql-architect` / `postgres-scaling-architect`. |
| **2** | `JetBrains/skills`, `stripe/ai`, `cloudflare/skills`, `google/skills`, `firebase/agent-skills`, `expo/skills`, `flutter/agent-plugins` | Declare only for repositories that use those platforms. |
| **3 (skip)** | Uncurated mega-aggregators, embedded npm-package skills | High injection/staleness/clash risk or redundant with dependency docs. |

## Rollout order

1. **Validate on a connected machine (verified 2026-12-31):** `rsk source add @android/skills` (no `--roots skills` — skills live at repo root across 46 directories, 0 symlinks, 0 submodules, 0 basename clashes), `rsk source trust @android/skills`, `rsk source scan @android/skills`.
2. **Audit native apps first:** Run targeted unpinned skills against `ralvafi` and `repuestos-edge-insiders` (requires `rsk >= 3.10.0`), writing dated reviews under each repo's `docs/reviews/`.
3. **Close `g1zk6n` remote-digest follow-ups** before scaling to more third-party repos.
4. **Land qualified bundle refs and mobile signals** (implemented alongside this doc), then add the `android` / `android-audit` bundles with verified member names from step 1.
5. **Add one companion note** in `skills/frameworks/android-architect/SKILL.md` §10 after the app reviews (single version bump).
6. **Showcase the source chain and upstream packs on `site/`** (interactive source-chain state view, upstream pack cards, Android stack preset, comparison table).

## Risks

- **Fail-closed blast radius:** Every declared git source joins bare-name resolution (`ADR 0003` rule 4). Keep only actively used repos declared and prefer qualified `@owner/repo/name` references in bundles and docs.
- **Duplicate skill basenames in upstream monorepos:** Strict indexing fails the whole source on `ErrDuplicate`. Always run `rsk source scan` first and narrow `--roots` / `--exclude`.
- **Unconfirmed remote digest updates:** Until [g1zk6n](../backlog/pending/g1zk6n-follow-ups-found-while-building-step-1f.md) closes, `rsk update` rewrites `.rsk/SKILLS.md` for pinned remote skills without re-confirming. Keeping upstream skills unpinned avoids exposing always-on context to silent churn.
- **Unverified `android/skills` tree:** Do not add `@android/skills` member names to `internal/config/catalog.toml` until step 1's scan confirms exact paths and no clashes.
