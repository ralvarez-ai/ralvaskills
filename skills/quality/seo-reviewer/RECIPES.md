# SEO Reviewer - Recipes

Report format, the sourced checklist, script and probe mechanics, triage.
Load alongside [SKILL.md](SKILL.md).

## 1. Report format

- **Verdict first**: one line per site - publishable, needs work, or blocked - then the findings.
- **Severity**: `defect` (breaks indexing, sharing or crawling - placeholder URLs, HTML robots, invalid JSON-LD), `warn` (degrades results or previews - long title, missing og set, no sitemap), `gap` (eligible-but-absent - no structured data where the page type supports one).
- **Group by root cause**: one finding for "no production hostname decided", not five per site.
- **Each finding**: severity, area, where (`file:line` or a curl), evidence, effect on search or sharing, fix, rough effort.
- **Include what works**, so a fix pass does not remove it.
- **Order the fixes**: quick wins (meta tags, alts), then shared causes (build-time sitemap generation, one hostname decision), then structural work.
- Report to the OS temp dir when it is long; never into the reviewed repository unless asked.

## 2. The checklist and its sources

Google documents no character limit for title or description; the familiar
windows are pixel proxies for truncation width (~580px title, ~920px
description on desktop). Every rule here has a source; cite it in the report.

| Check | Rule | Source |
|---|---|---|
| Title link | Unique and descriptive per page; important words first; Google rewrites weak titles regardless of length | [developers.google.com/search/docs/appearance/title-link](https://developers.google.com/search/docs/appearance/title-link) |
| Meta description | Describes the page, unique per page; truncated to device width; Google may rewrite it from page content | [developers.google.com/search/docs/appearance/snippet](https://developers.google.com/search/docs/appearance/snippet) |
| Canonical | Self-referencing absolute URL on every indexable page, one per page; sitemaps list the exact canonical URL (incl. trailing slash); `noindex` pages omit canonical | [developers.google.com/search/docs/crawling-indexing/canonicalization](https://developers.google.com/search/docs/crawling-indexing/canonicalization) |
| robots.txt | Serve at the origin root with 200 and text content (even for subpath-hosted sites); a 5xx makes Google pause crawling the whole site; a 404 is treated as allow-all; include at least one `User-agent:` directive (watch for bare Cloudflare Content Signals overrides); allow by default; end with an absolute `Sitemap:` line on the canonical host | [developers.google.com/search/docs/crawling-indexing/robots/intro](https://developers.google.com/search/docs/crawling-indexing/robots/intro) |
| Sitemap | Max 50,000 URLs and 50MB uncompressed per file, else a sitemap index; list unique, canonical, indexable URLs only - no duplicates, redirects, `noindex` or missing pages | [developers.google.com/search/docs/crawling-indexing/sitemaps/overview](https://developers.google.com/search/docs/crawling-indexing/sitemaps/overview) |
| Open Graph | Four required properties per page: `og:title`, `og:type`, `og:image`, `og:url`, each appearing once; `og:image:alt` should accompany `og:image`; verify `og:image` host matches canonical (or is an intentional CDN); `og:image:width`/`height` describe the image and mean nothing without it | [ogp.me](https://ogp.me/) |
| Twitter card | Include `twitter:card`, and `twitter:image` when `twitter:card` is `summary_large_image` | [developer.x.com/en/docs/twitter-for-websites/cards/overview/summary-card-with-large-image](https://developer.x.com/en/docs/twitter-for-websites/cards/overview/summary-card-with-large-image) |
| Structured data | All required properties for the chosen rich-result type, or the page is not eligible; markup must agree with visible content; verify with the Rich Results Test or Schema Markup Validator | [developers.google.com/search/docs/appearance/structured-data/search-gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery) |
| llms.txt | ~9% of the top 10k sites had a real llms.txt (Nov 2026 survey); optional, absence is not a defect. Deep audit in [aeo-reviewer](../aeo-reviewer/SKILL.md) | [llmsmarketing.com report](https://llmsmarketing.com/report/llm-crawler-access-llms-txt-2026/) (third-party survey) |

Thresholds the script uses, all proxies: title > 60 chars warn, description
> 160 chars warn, `og:image` target 1200x630 (1.91:1) - OGP sets no size;
the ratio is what most platforms render fully.

## 3. The script

```bash
python3 skills/quality/seo-reviewer/scripts/audit_seo.py <site-dir>
```

`<site-dir>` is the built output directory containing `index.html` (plus
optional subpages, `robots.txt` and `sitemap.xml`). For subpath-hosted sites
(e.g. `dist/fe/2027/`), pass the subpath directory containing `index.html`.
Prints one JSON object:

- `title`, `title_len`, `description`, `description_len`, `lang`, `viewport`, `robots_meta`, `meta_refresh`
- `canonical`, `og` (required + extra properties, `:` renamed to `_`), `twitter_card`, `twitter_image`
- `jsonld_types` (including `@graph` entries), `jsonld_invalid`
- `h1_count`, `h1_text` (tags stripped, no spaces inserted - run-ons stay visible)
- `img_count`, `img_missing_alt`
- `robots` (present, has_user_agent, sitemap_line, sitemap_urls, html, disallow_all, content_head), `sitemap` (present, url_count, duplicate_locs, hosts, html, valid, size_bytes)
- `pages` (summary for subpages beyond root `index.html`, excluding `404.html` / `404/index.html`)
- `flags`: `{level: defect|warn, code, detail}` (plus `page` on subpage flags), defects first; `flag_counts`

Newer checks worth noting: duplicate head tags (`*-duplicate`), `og:image` host
mismatch vs canonical (`og-image-host-mismatch`), missing `twitter:image` for
`summary_large_image`, `noindex` subpage hygiene (`noindex-has-canonical`,
`noindex-in-sitemap`), `<meta http-equiv="refresh">` stubs
(`redirect-meta-refresh`), `robots.txt` missing `User-agent:` or mismatched
`Sitemap:`, and `sitemap.xml` duplicate `<loc>`, exact canonical match, and
missing indexable subpages.

Exit codes: 0 no defects, 1 at least one defect, 2 usage or read error.
Stdlib only; no network. Tests: `python3 -m unittest discover -s tests`
from the skill directory.

## 4. Live probes

The dist tells what the build ships; the host tells what crawlers get.

```bash
# robots.txt at the ORIGIN ROOT (even for subpath sites): check status, type, User-agent, Sitemap
curl -sS -o /dev/null -w '%{http_code} %{content_type}\n' https://HOST/robots.txt
curl -sS https://HOST/robots.txt | head -n 20
# X-Robots-Tag header: must not leak noindex/none onto production pages
curl -sSIL https://HOST/ | grep -i '^x-robots-tag:' || echo 'no X-Robots-Tag'
# Every og:image in live HTML (catches duplicate tags and broken sibling-subdomain URLs)
curl -sSL https://HOST/ | grep -oiE '<meta[^>]+property="og:image"[^>]*>' | sed -nE 's/.*content="([^"]+)".*/\1/Ip' | while read -r u; do
  printf '%s -> ' "$u"
  curl -sSL -o /dev/null -w '%{http_code} %{content_type}\n' "$u"
done
# missing pages must 404, not 200 with an empty shell
curl -sS -o /dev/null -w '%{http_code}\n' https://HOST/definitely-missing-page
# alias domains must 301 to the canonical origin, not serve 200 duplicate content
curl -sS -o /dev/null -w '%{http_code} -> %{redirect_url}\n' https://ALIAS_HOST/
# what the live head serves (diff it against the dist head)
curl -sS https://HOST/ | grep -oE '<title>[^<]*|rel="canonical"[^>]*|property="og:[^"]*"[^>]*' | head -n 20
```

An SPA host that answers every path with `index.html` and 200 is itself a
finding: `/robots.txt`, `/sitemap.xml` and real 404s all get shadowed. A live
`/robots.txt` containing only Cloudflare Content Signals comments (no
`User-agent:` and no `Sitemap:`) usually means the dist shipped without a
`public/robots.txt` file.

## 5. Structured data by page type

Pick the type from what the page is; validate against the gallery's required
properties before reporting eligibility.

| Page | Type(s) that fit |
|---|---|
| Marketing site root | `Organization`, `WebSite` |
| Software or product page | `SoftwareApplication` (add `applicationCategory`, `operatingSystem` when known) |
| Physical product | `Product` + `Offer` |
| Blog or article | `Article` (+ `Person` author, `datePublished`) |
| Deep lists | `BreadcrumbList` |
| Personal site | `Person` |

`FAQ` and `HowTo` rich results are restricted or deprecated in Google Search;
do not propose them without checking current gallery status first.

## 6. Triage before reporting

- **Stale build**: `git log --since <build date> -- <site sources>` or compare
 dist and source hashes. Never report findings against a stale dist.
- **Deploy-time generation**: sitemap, canonical and robots lines are often
 injected at deploy (a `SITE_URL`-gated prerender is the common shape). Read
 the build scripts and diff local `dist/` against live HTML; absence in a
 local build without the variable is expected, not a defect - report it as
 "verify the deployed build sets it".
- **Sibling subdomains**: when a project serves an API or registry on a
 sibling subdomain (e.g. `docs.example.com` vs `app.example.com`), check
 `og:image` origins and `DEFAULT_SITE_URL` constants separately from
 `canonical`.
- **Intentional `noindex` and redirect stubs**: do not flag missing OG/canonical
 on intentionally `noindex` subpages (only check they stay out of the sitemap
 and omit canonical). For `<meta http-equiv="refresh">` stubs, check canonical
 is absolute and recommend replacing with an HTTP `301`.
- **Placeholder vs undecided**: a placeholder (`*.example`) in source is a
 defect even if the site is internal; an absent canonical on an internal site
 may be deliberate - say so instead of flagging.
- **Internal-only hosts**: canonical gaps behind sign-in are out of scope;
 note the exclusion in the report.

## 7. Worked example: head before and after

Before - placeholder origin, orphan dimension pair, run-on h1:

```html
<link rel="canonical" href="https://widgets.example/">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<h1><span>Widgets that</span><span>last.</span></h1>
```

After - real origin, the image the pair describes, spaced h1 text:

```html
<link rel="canonical" href="https://acme.dev/">
<meta property="og:image" content="https://acme.dev/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<h1><span>Widgets that</span> <span>last.</span></h1>
```
