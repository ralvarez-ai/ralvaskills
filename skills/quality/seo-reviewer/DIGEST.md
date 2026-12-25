# seo-reviewer (digest)
SEO audit of static and marketing sites on the built dist plus live probes: head metadata, canonical, Open Graph, structured data, robots.txt, sitemap, h1 text and alts; ranked report with sources.
## Always-on rules
- Propose, never edit; every finding has evidence (script output, curl, or file:line).
- Audit the built dist, not the source; never audit a stale build.
- Character windows are pixel proxies: long title/description are warnings, not defects.
- Placeholder URLs (example, .test, localhost) in canonical or og tags are defects.
- The four required Open Graph properties: og:title, og:type, og:image, og:url.
- A 5xx on robots.txt pauses crawling of the whole site; an SPA fallback returning HTML for /robots.txt shadows the real file.
- Check live `X-Robots-Tag` for `noindex` leaks and verify `og:image` follows redirects to `content-type: image/*`.
- Sitemaps list canonical, indexable URLs only; 50,000 URLs and 50MB per file.
- Check build scripts before reporting a gap: sitemaps and canonicals are often deploy-time generated.
- Say what was not checked.
## Hard constraints
- Never judge rendering from source alone; rendering claims come from the live host or a browser.
- Never edit the site during a review.
Invoke the full skill when: asked to audit a site's SEO, search visibility, or social/link previews.
Full guide: invoke the seo-reviewer skill.
