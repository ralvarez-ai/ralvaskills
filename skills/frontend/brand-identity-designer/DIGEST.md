# brand-identity-designer (digest)

Visual identity and logo systems: evidence first, tokens, dated logo rounds, vector masters and ADR handoff.

## Always-on rules
- Inventory existing assets and defects before drawing; separate constraints from taste; keep equity when it works.
- Define surfaces first (110/32 px avatar, 16/32 px favicon, watermark, dark/light, one-colour) and ask the owner for the hard-to-reverse picks.
- System: raw vs semantic tokens; 4-6 core colours (check CMYK/spot-ink gamut before locking print accents); at most 2 families plus mono; one repeatable shape motif.
- Four logo roles: vertical lockup, horizontal lockup, short mark, one-colour mark; document minimum width and clear space.
- Iterate in dated mockup-architect galleries; at most 3 directions; test at real pixels on white, dark, accent and single colour; show in context.
- Contrast: WCAG AA 4.5:1 normal text, 3:1 large text and UI; logos are exempt from 1.4.3 but still test legibility. Run scripts/contrast.py.
- Masters: SVG viewBox, outlined paths or pure geometry, no embedded rasters or external fonts, explicit hex fills on standalone/one-colour masters (`currentColor` inline UI icons only); gate with `../svg-designer/scripts/check_svg.py`. Export PNG from master; opaque `apple-touch-icon` (180x180) and PWA icons with 12-16% padding, maskable 80% safe zone, 16u integer favicon cut, dark-tab ink or rounded plate, Android monochrome XML, `<head>` links + `/theme-init.js`.
- Owner decision goes to an ADR; retire old marks and forbid typo, third-party and likeness files; keep one system in circulation.

## Hard constraints
- Never put a third-party logo beside the brand mark or use a real person's likeness without a release.
- Never ship a mark that only reads large, only on light grounds, or relies on a font that may be missing.
- Never edit raster logos as source of truth or leave two competing logo systems live.

## Review
8-line rubric in references/LOGO_CHECKS.md; ship at 12/16 or more with no 0 on distinctiveness, small-size legibility, rights or vector quality.

Invoke the full skill when: auditing a brand, designing or refining a logo, lockup or short mark, choosing a palette or type system, or writing identity usage rules.

Full guide: invoke the brand-identity-designer skill.
