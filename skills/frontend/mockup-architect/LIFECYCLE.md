# Mockup layout, sharing and lifecycle

Suggested repo layout, versioned shared library rules, lifecycle statuses and pruning guidance for mockups. Part of [SKILL.md §2](SKILL.md#2-layout-sharing-and-lifecycle).

## 1. Suggested repo layout

```text
mockups/
  README.md                 # collections, active round, one-line rows
  .gitignore                # ignore capture/cache output
  _shared/
    v1/
      tokens.css            # design tokens, themes, variants, base/reset, document header
      mockup.css            # stock frames, controls, phone sheets, notes, gallery, spec tables
      pv-bar.css / pv-bar.js
      fonts/                # shared self-hosted faces when needed
      verify-mockup.mjs     # browser verification recipe/script (optional, needs Playwright + axe)
      README.md             # what v1 guarantees and how a round uses it
  ui-proposals/
    2026-12-14/
      README.md             # status, question, verification, related doc
      index.html
      overview.html
      ledger.html
      components.html
      round.css             # round-specific classes only
```

## 2. Sharing and versioning

- Put tokens, stock mockup chrome (document header, desk/phone frames, common controls), `pv-bar`, fonts and verification helpers once, under a version.
- Old rounds stay pinned to the version they were drawn with; a breaking change creates `vN+1` instead of editing `vN`.
- Do not retrofit old rounds just for cleanup; edit them only to fix broken links or when asked.
- A round folder holds page HTML, its `index.html` gallery, a `README.md`, round-specific CSS and only the reference images it needs.

## 3. Lifecycle statuses and pruning

- **Lifecycle statuses:** `proposal`, `decided`, `shipped`, `superseded`, `dropped`. Record the status and `supersedes`/`superseded_by` in the round README and the root index row.
- **Pruning:** superseded rounds that docs still link move to `archive/`; rounds nothing links are dropped (Git history keeps them).
- Delete unreferenced capture folders; add capture directories (`shots/`, `.cache/`, `_captures/`) to `mockups/.gitignore`.
- Compress kept screenshots (WebP preferred for large boards).
- Treat 50 MB of tracked mockups as a soft review threshold: prune, compress, or move historical rounds to a separate archive/repo when it is crossed.
- Never edit an old round's completed content to make a new round's shared library fit; pin versions instead.
