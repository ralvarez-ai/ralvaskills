---
title: Record 2026-12-18 scan wiring, skill publish and rsk sweep work
priority: p3
section: ralvaskills
topics:
    - tooling
    - sweep
---
## Landed 2026-12-18 (fourth session: security scans, skills, rsk)

- Dependency sweep: 7 GPG commits (plc-platform 7fe1b2a6, openplc e311b16,
  openplc-scan-recorder be8f8b7, autoplc-harbor 12f8447, autoplc 8449eff,
  iec-diagrams b501d6e + changelog 08c8287) - unpushed.
- CVE-scanner estate audit: cve-scanner-audit.json (139 records). Estate
  standard: trivy baseline + govulncheck v1.10.0 (go), uv audit --frozen
  (python), pnpm/npm audit --audit-level high (web).
- Scan-task wiring: 54 repos (47 Taskfiles scan: + scan:go|python|web;
  7 workflow-only repos; 9 more active dep-bearing repos) - UNCOMMITTED,
  commit decision pending. Findings: scada-kit + explainers critical vite;
  openhands-plc orjson CVE-2026-111182/111186 (no fix); uns-thesis high
  DOMPurify GHSA-hrxw-jjj6-2g2j; moderates in ui/ralvarez.dev/iec-diagrams;
  codesys govulncheck pin v1.1.4 drift.
- Skills published: repo-tooling-architect 1.14.1 + test-designer 1.8.1
  (scan cadence, tier-to-task map, hand-typed repo commands in AGENTS.md) -
  f390e72 + 055af24, tags + registry index pushed.
- rsk update sweep: 119 repos, all rc=0; 89 SKILLS.md + 87 rsk.lock
  refreshed, 5 rsk.mod renames (web-app-planner/reviewer -> app-planner/
  app-reviewer); 114 repos now carry UNCOMMITTED .rsk/ changes.

Context: ~/Dev/major-sweep-2026-12-18/HANDOFF-PROMPT.md (fourth-session
section) + cve-scanner-audit.json + wiring-facts.json.
