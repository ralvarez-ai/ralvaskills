---
title: Record the 2026-12-28 sitemap and lo-fi wireframe additions
priority: p3
section: ralvaskills
topics:
    - skills
    - frontend
---
Durable state record for the frontend design chain gap closure,
committed 2026-12-28 (7381aad).

What: concept design stopped at a two-level information architecture
with no URL-level artifact, so sitemap design was left to whoever
built the site, and mockup work jumped from an ASCII homepage sketch
to high-fidelity HTML with no structure-first step.

Scope:
- website-concept-designer 2.1.0: every concept doc carries a
  URL-level sitemap (one line per page: purpose, nav level,
  indexable vs noindex + reason, slug convention, redirects/
  aliases); template added to REFERENCE.md; hand-off names the
  framework skills for generation and seo-reviewer for the
  post-build audit.
- app-planner 2.2.0: section 2 is now "Flows, screen map and URL
  map" - every route gets URL semantics (slug, canonical,
  indexability, redirects), the app's sitemap; section 3 routes the
  hardest screens lo-fi first.
- mockup-architect 1.8.0: "Lo-fi wireframes (structure before
  style)" mode - grayscale boxes, system font, size classes not
  devices, the four data states, no tokens or pv-bar; promotes into
  the hi-fi round in the same folder. Which-method table gains the
  structure-not-settled row.

Re-verify: the three DIGEST.md files stay under the 3200-byte
budget (check-digests.sh); anchors in the new sections resolve
against github-slugger; registry preview lists the three minors.
