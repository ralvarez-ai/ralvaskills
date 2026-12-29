# seo-reviewer (digest)
SEO audit of static and marketing sites on the built dist plus live probes: head metadata, canonical, Open Graph, structured data, robots.txt, sitemap, h1 text and alts; ranked report with sources.
## Always-on rules
- Propose, never edit; every finding has evidence (script output, curl, or file:line).
- Audit the built dist, not the source; never audit a stale build.
- Character windows are pixel proxies: long title/description are warnings, not defects.
- Placeholder URLs (example, .test, localhost) in canonical or og tags are defects.
- The four required Open Graph properties: og:title, og:type, og:image, og:url, once each (duplicate `og:image` tags break unfurlers that pick the first one); flag `og:image` host mismatch vs `canonical`.
- A 5xx on origin-root robots.txt pauses crawling of the whole site (even for subpath deployments); verify `User-agent:` and `Sitemap:` exist (bare Cloudflare Content Signals omits both); an SPA fallback returning HTML shadows the real file.
- Check live `X-Robots-Tag` for `noindex` leaks, probe every `og:image` from live HTML through redirects to `content-type: image/*`, and check alias domains `301` to canonical.
- Sitemaps list unique, canonical, indexable URLs only (exact match incl. trailing slash); 50,000 URLs and 50MB per file.
- Respect intentional `noindex` subpages (no canonical/OG expected) and flag `<meta http-equiv="refresh">` stubs.
- Check build scripts before reporting a gap: sitemaps and canonicals are often deploy-time (`SITE_URL`) generated; compare against live HTML.
- Say what was not checked.
## Hard constraints
- Never judge rendering from source alone; rendering claims come from the live host or a browser.
- Never edit the site during a review.
Invoke the full skill when: asked to audit a site's SEO, search visibility, or social/link previews.
Full guide: invoke the seo-reviewer skill.
