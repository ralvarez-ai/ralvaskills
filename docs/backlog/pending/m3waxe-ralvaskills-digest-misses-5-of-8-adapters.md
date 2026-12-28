---
title: 'ralvaskills: digest misses 5 of 8 adapters'
priority: p0
section: tech-debt
topics:
    - audit-2026-12-27
---
`internal/digest/digest.go:174` hardcodes 3 tool folders, but the `tool` registry knows 8 adapters' `ProjectSkillsDir`. `LoadInstalled` misses gemini/kimi/droid/etc.

Fix: derive the folder list from the adapter registry instead of hardcoding.