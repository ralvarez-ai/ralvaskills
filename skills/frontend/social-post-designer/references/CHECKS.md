# Pipeline checks

Detailed rules for [social-post-designer](../SKILL.md). Run checks on every rendered output and
block on any `fail`; warnings are reviewed by a person. Keep the check code in the product repo,
not pasted into each template.

## 1. Output and format

| Rule | Pass condition |
| --- | --- |
| Canvas | Matches the spec: 1080x1350 feed, 1080x1080 legacy square, 1080x1920 story or reel |
| Carousel | Every slide has the same ratio; total count within the platform limit |
| Publishing file | JPEG, sRGB, quality around 90 for images; H.264/AAC MP4, yuv420p, `+faststart` for video |
| Render errors | Zero console errors and zero page errors; every image and font loaded |
| File naming | Deterministic from the spec name and variant overrides; no hand-named finals |

Check dimensions, format and JPEG component count (rejecting CMYK/grayscale) with the bundled
helper. `check_images.py` does not parse ICC profiles, so verify sRGB at export time or with
Pillow/ImageMagick:

```sh
python3 scripts/check_images.py --format jpeg --expect 1080x1350 out/*.jpg
python3 scripts/check_images.py --ratio 4:5 out/*.png
```

## 2. Crop and safe zones

- **Feed:** the profile grid shows the centre 3:4 crop of a 4:5 post. On a 1080x1350 canvas the
  visible grid crop is about 1012x1350, leaving 34 px at each side. Headline and product stay
  inside `x = 34..1046`; add a little margin for the UI.
- **Story and reel:** 1080x1920. Keep the top 250 px and bottom 340 px free of text, logo and
  CTA at minimum. That leaves the vertical band `y = 250..1580` for content. Link stickers, poll
  stickers and longer captions can occupy more; Instagram's link-sticker guidance suggests
  leaving roughly 14% of the top (270 px) and 20% of the bottom (384 px) clear, so keep the CTA
  above `y = 1536` when a link sticker is used. Verify a real device before a big change.
- **Reel cover:** judge it in the centre 3:4 crop, not only in the full 9:16 frame.
- **Horizontal margin:** keep important text at least 34 px from the left and right edge.
- Check the glyph bounding box, not the CSS block box: a full-width block with centred text can
  report the wrong edge. The Range API in a browser gives the glyph rectangle.

## 3. Typography

- On a 1080 canvas, headline at least 80 px, body at least 28 px, nothing under 20 px.
- Judge the thumbnail at 200 px wide: the headline must still read. One headline per post and at
  most three text levels.
- Fit long words by reducing font size within a floor, never by hiding overflow or clipping
  letters. In flex and grid layouts set `min-width: 0` and `minmax(0, 1fr)` on text tracks.
- Large text for WCAG contrast means at least 24 px, or at least 18.66 px when bold.

## 4. Contrast against the rendered ground

- Normal text: 4.5:1. Large text and meaningful graphics or interface boundaries: 3:1 (WCAG 2.2
  AA SC 1.4.3 and SC 1.4.11).
- Serve templates over a local `127.0.0.1` HTTP server when running automated contrast or axe
  checks; Chromium's `file://` opaque origin blocks cross-file `document.styleSheets` reads.
- Resolve the actual ground: walk up the DOM until an opaque background colour is found. If the
  ground is a gradient, photo or texture, treat it as unknown and require a solid panel or a
  manual check. Do not compute contrast against a token that the element does not actually sit
  on.
- Keep decorative textures off the solid ground check: render them in a sibling overlay so the
  canvas background stays a plain colour for checks, while the text remains readable in the
  screenshot.
- Use the contrast helper from the identity skill on every documented token pair:
  `../brand-identity-designer/scripts/contrast.py` (from this skill folder).
- White on a saturated accent often fails body contrast; keep that colour for large text, bold
  labels or graphics, or place the small text on a dark or white panel.

## 5. Photo alpha and asset checks

- On any non-white palette, sample the four corners of each visible photo marked as a cutout
  slot (for example `data-photo-mode="cutout"`). If at least three corners have alpha above 200,
  the cutout has an opaque box: fail and send it to cutout or segmentation. Exclude full-bleed
  or framed real-scene photography (for example `data-photo-mode="scene"`), which intentionally
  has `alpha = 255` at all four corners. Run Playwright corner-alpha checks over a local
  `127.0.0.1` HTTP server; `file://` taints `<canvas>` `getImageData()`.
- Flat studio backgrounds can be flood-filled from the border; enclosed white (handles, loops)
  and busy backgrounds need a model-based remover. Never accept a white interior on a dark
  ground.
- Verify the photo path exists before rendering and fail fast with the spec name and field name.
- Check stock and rights metadata: own photo, customer photo with permission, or licensed stock.

## 6. Spelling, sample data and copy gates

- Run a real dictionary for the post language (for example `hunspell` with the locale
  dictionary) plus a curated list of common typos and missing accents. If the dictionary binary
  or language pack is missing, emit a warning that names the fallback and do not claim the full
  spelling check passed.
- Detect sample markers such as `(sample)`, `(muestra)` or placeholder prices, and block
  publishing when any remain. Checking at render time is not enough: keep the same gate on the
  publish queue.
- Require caption, alt text and CTA on every publishable spec. The caption starts with the hook
  line, has one call to action and 3-5 specific hashtags. Alt text names what is shown and any
  key fact (model, part number, price if real).
- Check the footer CTA matches the caption CTA wording.

## 7. Rights gate

Automatic checks can flag a known logo or watermark file name, but a person must confirm the
rights review before the first publish and whenever the source photo changes:

- No manufacturer or third-party logo beside the brand mark; write the model or product name as
  text unless a written licence allows the mark.
- No real person's likeness or quote without a release.
- No stock photo without a licence covering the surface and period.
- No unlicensed music; licensed music cannot be added through the publishing API.

## 8. Check result contract

A run returns a list of issues with `level` (`fail` or `warn`), `rule` and `detail`, plus the
rendered file and variant. A failed check exits non-zero and stops the queue. A warning is
printed with the file so the reviewer sees it; warnings never hide a failure. Keep the summary
line short: files checked, failures and warnings.

## Sources checked

- Meta, Instagram Platform Content Publishing API (limits, JPEG requirement, carousel, stories
  and reels): https://developers.facebook.com/documentation/instagram-platform/content-publishing
- Instagram Help Center, photo and video resolution and aspect ratios:
  https://help.instagram.com/1631821640426723 and https://help.instagram.com/1038071743007909
- W3C, WCAG 2.2, SC 1.4.3 and SC 1.4.11: https://www.w3.org/TR/WCAG22/
