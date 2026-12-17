---
title: '`ralvaskills` leftovers from the 1.12.0 publish'
priority: p3
section: ralvaskills
topics:
    - global
---

the registry tarball strips the executable bit of every skill `assets/*.sh` (installed copies are 644, so they run through `bash` or a task target); teach `cmd/generate-registry` to keep the modes, and run `rsk update --global` when the global copies should leave `go-architect` 1.10.0 and `repo-tooling-architect` 1.4.0

Moved from identity#tsgnq3.
