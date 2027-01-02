---
title: Extract reusable GitHub Actions and workflows (private-go-modules, site, release, scan, android)
priority: p2
section: tech-debt
topics:
    - ci
    - reuse
    - actions
---
114-repo duplication audit 2027-01-01 found drifted CI definitions across repos:

- `.github/actions/private-go-modules/action.yml`: 4 repos, 4 variants
- `.github/workflows/check-site.yml` & `deploy-site.yml`: 8 repos each, all drifted
- `.github/workflows/release.yml` & `scan.yml`: 5 repos each, all drifted
- `.github/workflows/android.yml`: 3 repos, 3 variants

Centralize as reusable workflows / composite actions (`uses: ...@v1`).
