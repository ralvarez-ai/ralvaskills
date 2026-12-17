---
title: 'Land the in-progress work that overlaps the module move in `autoreports`, `ralvapass`, `ralvasend` and `ralvaskills`'
priority: p2
section: ralvaskills
topics:
    - go-module-host
    - ralva-dev
---
The per-repo halves now live in `autoreports`, `ralvapass` and `ralvasend`. What remains here is this repo's one file with edits in a file the module move also touched. Commit the owner's work, then verify `go build ./...` from a clean checkout of `HEAD`.
