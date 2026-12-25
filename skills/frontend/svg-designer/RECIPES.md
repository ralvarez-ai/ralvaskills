# SVG Designer - Recipes

Implementation skeletons referenced from [SKILL.md](SKILL.md). Keep canonical masters free of
`<text>`, external refs and embedded rasters.

## 1. Standalone 1-ink brand master skeleton

Use `fill-rule="evenodd"` so inner cutouts stay genuinely transparent on any ground. Omit
static `id` attributes inside standalone masters so repeated inline embeds never collide:

```xml
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img" aria-label="Brand short mark">
  <title>Brand short mark</title>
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

Meaningful inline diagram (generate unique IDs per instance, for example React `useId()`, so
multiple instances and `display: none` copies never collide on `id` or `<defs>` refs):

```tsx
const uid = useId();
return (
  <svg viewBox="0 0 320 120" role="img" aria-labelledby={`${uid}-title ${uid}-desc`}>
    <title id={`${uid}-title`}>Order flow</title>
    <desc id={`${uid}-desc`}>Spec input flows into renderer and outputs verified PNG.</desc>
    {/* pure vector shapes */}
  </svg>
);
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

## 5. Programmatic font-to-path outlining (`fonttools` + `uharfbuzz`)

Default to `fonttools` (with `brotli` for `.woff2`) plus `uharfbuzz` in Python, or `opentype.js`
in JS. Do **not** hand-roll a WOFF1 `glyf` parser: it breaks on `.woff2` (Brotli + transformed
tables), CFF/OTF (`OTTO`, no `glyf`), composite glyphs (`numberOfContours < 0`, such as accented
Latin `á`/`é`/`ñ`/`ü`) and off-curve start points, and it drops `kern`/`GPOS` kerning.

```python
import io
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
import uharfbuzz as hb

def text_to_svg_path(font_path: str, text: str, font_size: float, baseline_y: float = 0.0) -> str:
    tt = TTFont(font_path)  # supports .ttf, .otf (CFF), .woff, and .woff2 (with brotli)
    glyph_set = tt.getGlyphSet()
    glyph_order = tt.getGlyphOrder()
    scale = font_size / tt["head"].unitsPerEm

    sfnt_buf = io.BytesIO()
    tt.flavor = None  # uharfbuzz expects raw SFNT/TTF/OTF bytes, not compressed woff/woff2
    tt.save(sfnt_buf)
    hb_font = hb.Font(hb.Face(sfnt_buf.getvalue()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf)

    cursor_x = 0.0
    parts: list[str] = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = glyph_order[info.codepoint]
        rec = DecomposingRecordingPen(glyph_set)
        glyph_set[name].draw(rec)
        svg_pen = SVGPathPen(glyph_set, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        x = cursor_x + pos.x_offset * scale
        y = baseline_y - pos.y_offset * scale
        rec.replay(TransformPen(svg_pen, (scale, 0, 0, -scale, x, y)))
        if cmds := svg_pen.getCommands():
            parts.append(cmds)
        cursor_x += pos.x_advance * scale
    return " ".join(parts)
```

Verify the generated paths visually beside the live font once before committing the SVGs. Note
that `uharfbuzz` needs raw SFNT bytes, which `tt.flavor = None` produces for `.woff`/`.woff2`
sources. In JS, `opentype.js` offers `font.getPath(text, x, y, size)` with kerning and
composite support for `.ttf`/`.otf`/`.woff` (pair with a `.woff2` decoder if needed).
