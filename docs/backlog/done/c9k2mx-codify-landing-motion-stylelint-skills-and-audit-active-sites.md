---
title: 'Codify landing, motion, and Stylelint rules in skills and audit active sites'
priority: p2
section: landing
topics:
    - landing
    - motion
    - css
    - tooling
related:
    - ralvaskills#v8m4rk
    - ralvaskills#p6w9dx
    - ralvaskills#n8c4wz
---
Follow-up to the Level-2 `ralvaskills/site` upgrade (`ralvaskills#v8m4rk`): remove the em dash from the page title, codify the proven craft and Stylelint rules in the existing frontend and tooling skills, audit all active sibling sites, and prepare the Cloudflare deploy.

## Completed (2026-12-26)

- **Site title & production build:** Updated `<title>` and `og:title` in `site/index.html` to `rsk | your agent asks, you approve, rsk installs` (CSP-hashed inline boot script untouched). Production build (`SITE_URL=https://rsk.ralva.dev`, `VITE_REGISTRY_HOST=skills.ralva.dev`) passed `pnpm lint` (Biome + Stylelint 0 errors), `typecheck`, `build` (`dist/sitemap.xml` -> `https://rsk.ralva.dev/`), and the `verify.mjs` mirror on port `4329` (`ALL CLEAN`; port `4321` was externally occupied).
- **Skills upgraded (generic, zero em/en dashes, digests valid, `registrygen --check` clean):**
  - `skills/frontend/landing-page-designer` `1.3.1 -> 1.4.0` (proposal vs shipped React/Astro/Vite builds, 5 interactive proof archetypes, hover-vs-selected / `scroll-margin-top` / range-scrubbed sparkline / oval-beacon / `replaceChildren` traps)
  - `skills/frontend/motion-designer` `1.1.0 -> 1.2.0` (`LazyMotion` async `domMax` + no SSR `initial={{ opacity: 0 }}`, scoped View Transitions `html[data-vt="local"]`, `mask-composite: exclude` specular rims + fine-pointer tilt, magnetic CTA wrappers, drum odometers, `::details-content` accordions, reduced-motion/forced-colors-gated `<animateMotion>`)
  - `skills/frontend/ui-ux-architect` `1.12.0 -> 1.13.0` (aligned `MOTION.md` and added `hovered ?? selected` + sticky-header `scroll-margin-top` rules)
  - `skills/tooling/repo-tooling-architect` `1.17.0 -> 1.18.0` (Biome + bare Stylelint naming pattern and Stylelint `18.x` entry in `STACK.md`)
  - Regenerated `docs/TOKEN_COUNTS.md`.
- **Active-sites audit & per-repo backlog items:** Audited all 8 active sibling sites (`ralvafi`, `ralvasend`, `ralvapass`, `ralvagym`, `ralvadocket`, `ralvarez.dev`, `repuestos-edge-site`, `automation-labs-mando/site`). Filed tailored upgrade + Stylelint backlog items in each of the 7 item-layout repos (`ralvafi#p8k3vt`, `ralvasend#t4v8bm`, `ralvapass#q5r9wk`, `ralvagym#m7n4cx`, `ralvadocket#w6z2hn`, `ralvarez.dev#y3c7gp`, `repuestos-edge-site#j9d5fq`) and updated `ralvaskills#p6w9dx` (including `automation-labs-mando/site` and em-dash `<title>` findings).
- **Deployed:** Deployed `ralvaskills` to `https://rsk.ralva.dev` (Cloudflare Worker version `149a2558-3044-415c-a9d0-70372ded0ba4`) after updating gitignored `site/.env` and rebuilding with `SITE_URL=https://rsk.ralva.dev` and `VITE_REGISTRY_HOST=skills.ralva.dev`; verified live `HTTP/2 200`, CSP inline-script hash, pipe `<title>` and `og:title`, and `sitemap.xml` (`https://rsk.ralva.dev/`).
