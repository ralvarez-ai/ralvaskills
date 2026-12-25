# social-post-designer (digest)

Spec-driven social content: specs, tokens and templates rendered to JPEG or MP4, checked before a person sees them.

## Always-on rules
- Feed default 1080x1350 (4:5); headline and product inside the centre 3:4 crop; square 1080x1080 is legacy.
- Story and reel 1080x1920; keep top 250 px and bottom 340 px free of text, logo or CTA at minimum (verify current app; stickers may need more).
- Carousel 1080x1350 per slide, same ratio on every slide; docs checked 2026-12 allow up to 20 slides (older docs said 10; verify).
- Series, not one-offs: 3-6 series, one layout, ground and header each; no more than two of one series in a row; one message, three text levels max, one footer CTA.
- Judge at 200 px: headline >= 80 px, body >= 28 px, nothing under 20 px on a 1080 canvas.
- Posts are specs plus templates; images and video are build output never hand-edited; PNG for review, JPEG sRGB around 90 for publishing.
- Checks block before critique: serve over local `127.0.0.1` HTTP (not `file://`), spelling in locale, WCAG AA contrast, sizes, crop and safe zones, JPEG component count (3, no CMYK/grayscale), cutout-slot alpha on non-white, sample data marked, caption and alt present.
- Critique with the 10-line rubric in references/RUBRIC.md; ship >= 14/20 with no 0 on stop power, honesty or rights; at most three changes per round; record dated reviews.
- Captions: hook line around 125 chars, one CTA matching footer, 3-5 specific hashtags; alt text names what is shown; a person approves before publish.
- Publishing: Meta async flow via short-lived/revoked HTTPS URL - create container, poll `status_code` until `FINISHED` (abort on `ERROR`/`EXPIRED`), then publish; carousels: children (`is_carousel_item=true`, per-slide `alt_text`) -> poll -> `CAROUSEL` parent -> poll -> publish; sRGB JPEG only; own queue (no API scheduling); docs checked 2026-12 list 100 API posts per rolling 24 h.

## Hard constraints
- No generated images of the product itself; no third-party logo beside the brand; no real person's likeness without release.
- Never publish sample prices, years or fitment; never add licensed music through the API; bake licensed or royalty-free audio into video.
- Never retune the series mix on one post's result; compare like with like monthly.

Invoke the full skill when: designing social templates or a system, planning or reviewing a feed, rendering posts, carousels, stories or reels, or turning catalog data into posts.

Full guide: invoke the social-post-designer skill.
