# svg-designer (digest)

Pure-vector SVG craft for brand marks, icons and diagrams: geometry, outlining, avatar crops, accessibility, security and deterministic raster exports.

## Always-on rules
- Standalone masters use an integer `viewBox`, zero `<text>` (outline glyphs to `<path>`), zero embedded `<image>` or `data:image/` rasters, zero external font/HTTP refs and no editor bloat.
- Use `fill-rule="evenodd"` or opposite winding for transparent cutouts and counters; never fake holes with white fills. Match one corner/bevel grammar across lockups and short marks.
- Keep circular-crop avatars safe (`r <= 92` on `200x200`; inner mark inside 72-76% diameter) and test at real 110, 48, 32 and 16 px. Ship light, dark and 1-ink mono variants (`currentColor` for UI icons).
- Outline lockup wordmarks programmatically with `fonttools` (`DecomposingRecordingPen` + `SVGPathPen`) + `uharfbuzz` or `opentype.js` (not hand-rolled WOFF1 `glyf` scripts) to support `.woff2`, CFF/OTF, composites/accents and kerning.
- Decorative inline SVGs carry `aria-hidden="true" focusable="false"`; meaningful standalone masters carry `role="img"` plus `<title>` with no static `id`. Scope/hash inline IDs (`useId()`) so multi-instance embeds and `display: none` never collide.
- Rasterize PNG/avatar/favicon exports directly from the SVG master via Playwright or Resvg; never upscale a raster.
- Lint every master with `python3 scripts/check_svg.py <path>` before handoff.

## Hard constraints
- Never ship `<script>`, `on*` handlers, `data:`/`javascript:` URIs, DTDs, `<?xml-stylesheet?>`, `<animate>`/`<set>`, CSS `@import`/`@font-face`, non-fragment `href`/`url()` or `<foreignObject>` in SVG assets, and never inject untrusted SVG with `innerHTML`. Serve uploaded `.svg` files from a sandboxed origin or with `CSP: default-src 'none'; sandbox` + `X-Content-Type-Options: nosniff` (or `attachment`).
- Never ship `<text>` or missing-font dependencies in canonical logo masters.
- Never distort aspect ratios or omit `viewBox` on reusable icons or marks.

Invoke the full skill when: authoring, auditing, optimizing, outlining or exporting SVG logos, icons, badges or technical diagrams.

Full guide: invoke the svg-designer skill.
