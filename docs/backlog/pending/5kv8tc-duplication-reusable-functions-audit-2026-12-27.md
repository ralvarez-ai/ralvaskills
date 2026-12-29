---
title: Duplication -> reusable functions (audit 2026-12-27)
priority: p2
section: tech-debt
topics:
    - audit-2026-12-27
---
Audit 2026-12-27 — Duplication -> reusable functions.

- `cmd/rsk/resolve.go:95` `allTargetDirs` vs `internal/update/check.go:206` `mergedTargetDirs` — the comment at check.go:206-213 admits the duplication ("duplicated in miniature here rather than imported"); behavior already diverged: `mergedTargetDirs` dedupes with a `seen` map, `allTargetDirs` does not, so `rsk catalog` can list a dir twice where the update check would not. — Move one implementation into an internal package (e.g. `internal/manifest` or `internal/install`) with dedupe, call from both.
- Two full tar.gz extractors with path-traversal guards and identical limits: `internal/git/archive.go:66` (`extractTar`, `Limits`, `entryTarget`, `writeEntry`) vs `internal/source/registry.go:284-383` (`extractTarball`, `extractTarEntry`, `tarEntryTarget`, `extractTarFile`, `tarLimits`). — Extract one bounded tar reader (e.g. `internal/archive`) used by both; `git.Limits` is already exported and could be the single type.
- index.json schema defined three times: `internal/registrygen/registrygen.go:50-75` (`Index`/`SkillEntry`/`VersionEntry`, exported), `internal/registryremove/registryremove.go:35-58` (`index`/`skillEntry`/`versionEntry`, unexported, field-identical), `internal/source/registry.go:54-80` (`IndexEntry`/`IndexVersion`/`Index`, read-side subset); plus `semverRe = regexp.MustCompile(...)` duplicated at registrygen.go:47 and registryremove.go:32. — One `internal/registry` package owning the index schema, the semver regexp, and index read/write; registrygen, registryremove and source consume it.
- `site/scripts` chrome discovery + mockup path repeated: `chromePath()` defined in `compare.mjs:19`, `og.mjs:9`, `shots.mjs:14`, `verify.mjs:45`; the same `~/.cache/ms-playwright` lookup inlined in `compare-behaviour.mjs`, `compare-film.mjs`, `compare-states.mjs`; mockup path `../mockups/ui-proposals/2026-11-04/${MOCK ?? 'direction-4-combined.html'}` in `compare-behaviour.mjs:31`, `compare-film.mjs:30`, `compare.mjs:38`, `compare-states.mjs:53`. — One `site/scripts/lib/browser.mjs` exporting `chromePath()` and `mockFile()`; every script imports it.
- `cmd/rsk/source.go:211` `writeJSON(w io.Writer, ...)` vs `internal/registrygen/registrygen.go:246` `writeJSON(path string, ...)` — same "encode indented JSON, wrap errors" job, two shapes (minor). — One helper in `internal/fsx` or `cmdx` taking an `io.Writer`, path variant wrapping it.
- Section-header pattern `<div className="rule" aria-hidden /> + <Eyebrow> + <h2 id=...>` repeated in 10 files: `site/src/sections/{Catalogue,Faq,QuickStart,ThisRepo,Tools,Trade,Writes,Commands,Files,Signals}.tsx` (e.g. Commands.tsx:9-11, Faq.tsx:58-60, Signals.tsx:116-118). — A `SectionHeader` component (rule + eyebrow + titled h2 with reveal) in `components/ui`; each section passes id/eyebrow/title.
- `site/src/sections/Hero.tsx:10-11` — `INSTALLED` and `PROPOSES` are the identical expression (`profile.candidates.map((c) => \`${c.skill} ${c.latest}\`).join(' · ')`) — one constant, or delete the unused one.
- `site/src/sections/Hero.tsx:19` + `site/src/components/Manifest.tsx:90+` — two components hand-assemble `useFilm` timelines with the same `show/type/hideAll` primitives — extract `buildSteps(entries)` helper; the ms numbers stay local.
- 8 sections repeat `<Eyebrow>…</Eyebrow>` + `<h2 id=… className="reveal">` shell (`Commands.tsx:9-10`, `Faq.tsx:59-60`, `Files.tsx:52-53`, `QuickStart.tsx:10`, …) — one `SectionHeader` component.
- `site/src/components/ui/cx.ts` — reimplements edge-site's `src/lib/cn.ts` (see cross-repo).

Source: repo-audit-2026-12-27/ralvaskills.md

Update 2026-12-29: the two `writeJSON` helpers are now one `fsx.WriteJSON(io.Writer, any)` in `internal/fsx/json.go`, used by `cmd/rsk/source.go` and `internal/registrygen/registrygen.go`. Remaining: the other duplication bullets (target dirs, tar extractors, index schema, site browser helpers, section headers, film steps, `cx.ts`).
