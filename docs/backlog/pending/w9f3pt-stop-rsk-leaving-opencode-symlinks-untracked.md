---
title: Stop rsk from leaving .opencode skill symlinks untracked in consumers
priority: p3
section: ralvaskills
topics:
    - rsk
    - opencode
---
`.claude/skills/` is ignored in every consumer, but seven of the repos touched
in this pass had no `.opencode/skills/` entry, so `rsk install` left a dozen
skill symlinks into `~/.config/rsk/cache` showing as untracked forever. They
were ignored by hand in that pass.

Pick one:

- have `rsk install`/`new` ensure the ignore entry next to the symlinks it
  writes, as part of the same generated block idea that owns the tool configs;
- or document the entry in the adapter docs and drop it from the consumer
  setup step.

Symlinks into a machine-local cache should never be committable; a consumer
that commits them breaks on the next machine.

Status 2026-12-18: the estate rsk sweep committed 114 refreshed `.rsk` locks (GPG) but did
not change `rsk` itself, so the tool-side fix is still open: `rsk install`/`new` should ensure
an ignore entry next to the symlinks it writes. Consumer state is clean - the seven repos from
the November pass were ignored by hand, and none of the repos the 2026-12-18 sweep skipped
carry untracked `.opencode`/`.claude` symlink dirt.
