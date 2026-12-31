---
title: 'react-architect: add offline-first TanStack Query + Workbox pitfalls, TanStack Router RBAC/lazy patterns and dual-timezone test gate'
priority: p1
section: ralvaskills
topics:
    - react-architect
    - offline
    - router
---
Codify `gcTime >= maxAge`, `401`-only IDB wipe (never wipe on network `TypeError`), `networkMode: "offlineFirst"` paused-query root guards, `.woff2` Workbox precaching, TanStack Router `beforeLoad` RBAC guards / `<Link>` / URL-synced tabs / lazy routes, and running unit tests under both `TZ=UTC` and local TZ.