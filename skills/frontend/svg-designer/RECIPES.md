# SVG Designer - Recipes

Implementation skeletons referenced from [SKILL.md](SKILL.md). Keep canonical masters free of
`<text>`, external refs and embedded rasters.

## 1. Standalone 1-ink brand master skeleton

Use `fill-rule="evenodd"` so inner cutouts stay genuinely transparent on any ground:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-labelledby="mark-title">
  <title id="mark-title">Brand short mark</title>
  <path
    fill="#141517"
    fill-rule="evenodd"
    d="M100 8 A92 92 0 1 0 100 192 A92 92 0 1 0 100 8 Z M58 48 V152 H148 V126 H86 V111 H123 L134 89 H86 V74 H148 V48 Z"
  />
</svg>
```

Check that the outer circle stays within `r <= 92` (leaving padding for anti-aliasing inside a
`200x200` canvas) and that the inner mark occupies roughly 72-76% of the diameter.

## 2. Accessible inline UI icon vs meaningful diagram

Decorative icon inside a button that already has visible text or `aria-label`:

```html
<button type="button">
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" focusable="false">
    <path d="M5 12h14M13 6l6 6-6 6" />
  </svg>
  Continue
</button>
```

Meaningful standalone diagram:

```html
<svg viewBox="0 0 320 120" role="img" aria-labelledby="flow-title flow-desc">
  <title id="flow-title">Order flow</title>
  <desc id="flow-desc">Spec input flows into renderer and outputs verified PNG.</desc>
  <!-- pure vector shapes -->
</svg>
```

## 3. Circular-crop real-pixel verification grid

Drop into a local HTML review page (never scaled up via CSS `transform`) to inspect clipping at
actual avatar and favicon sizes:

```html
<div style="display:flex;gap:16px;align-items:center;background:#141517;padding:24px">
  <img src="edge-mark.svg" alt="110 px avatar" width="110" height="110" style="border-radius:50%" />
  <img src="edge-mark.svg" alt="48 px avatar" width="48" height="48" style="border-radius:50%" />
  <img src="edge-mark.svg" alt="32 px avatar" width="32" height="32" style="border-radius:50%" />
  <img src="edge-mark.svg" alt="16 px favicon" width="16" height="16" />
</div>
```

Repeat on a `#FFFFFF` surface and a brand-accent surface to catch edge halos and contrast drops.

## 4. Headless Playwright PNG rasterizer

Render crisp PNG exports directly from the SVG master with exact pixel dimensions and true
transparency (`omitBackground: true`):

```js
import { readFile } from 'node:fs/promises';
import { chromium } from 'playwright';

async function exportSvgPng(svgPath, outPath, width, height) {
  const svg = await readFile(svgPath, 'utf8');
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    await page.setContent(
      `<!doctype html><style>html,body{margin:0;padding:0;background:transparent;overflow:hidden}svg{display:block;width:${width}px;height:${height}px}</style>${svg}`,
    );
    await page.screenshot({ path: outPath, omitBackground: true });
  } finally {
    await browser.close();
  }
}
```

Batch multiple exports inside one browser instance to avoid relaunch overhead. For favicons,
export `16x16` and `32x32` directly from the short mark rather than downscaling a 1024 px PNG.

## 5. Programmatic WOFF/TrueType `glyf` outlining notes

When converting a wordmark from a bundled `.woff` or `.ttf` font into pure `<path>` commands:

1. **Unpack tables.** Read `wOFF` header (`struct.unpack_from(">4s4sIH", data, 0)`), decompress
   entries with `zlib.decompress` when `comp_len < orig_len`, and map `head`, `hhea`, `hmtx`,
   `maxp`, `loca`, `glyf` and `cmap` (format 4).
2. **Decode glyph contours.** Simple TrueType contours store `(x, y, on_curve)` points. When
   two consecutive points are off-curve, insert an implicit on-curve midpoint
   `((p0.x + p1.x) / 2, (p0.y + p1.y) / 2)` and emit quadratic Bezier `Q` segments.
3. **Compose spacing and transform.** Advance `cursor_x` by each glyph's `hmtx` `advanceWidth`
   plus optional tracking in font units; scale by `target_cap_height / cap_units`; flip the
   vertical axis with `svg_y = baseline_y - font_y * scale`.
4. **Emit clean path data.** Round coordinates to 1 decimal (`0.1`) so files stay compact while
   preserving curve smoothness, and verify the result visually beside the live font once before
   committing the generated SVGs.
