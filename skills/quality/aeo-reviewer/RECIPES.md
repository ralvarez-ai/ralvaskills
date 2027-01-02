# AEO Reviewer - Recipes

Report format, sourced checklist, AI-crawler matrix, templates, script docs, live probes, and triage.
Load alongside [SKILL.md](SKILL.md).

## 1. Report format

- **Verdict first**: one line per site - ready, needs work, or blocked - plus the one-line AI-crawler policy summary (e.g. "training blocked, search allowed" or "all allowed by default").
- **Severity**:
  - `defect` - breaks machine ingestion or leaks wrong identity (HTML served for `/llms.txt` or `/robots.txt`, placeholder URLs, invalid JSON-LD, empty client-JS shell on an indexable page, broken internal links in `llms.txt`).
  - `warn` - degrades agent reading or drifts from spec (multiple or missing H1 in `llms.txt`, missing blockquote, oversized `llms.txt`, relative URLs, bare Content Signals block without `User-agent:`, skipped heading levels, missing `main` landmark).
  - `gap` - optional improvement (no `llms.txt`, no `llms-full.txt`, no `sameAs`/`dateModified` provenance where relevant).
- **Policy matrix**: list each detected or standard AI bot with category (`training`, `control_token`, `search`, `user_fetch`), effective rule (`allow`, `disallow`, `unspecified`), and source (`explicit` vs `inherited *`).
- **Group by root cause**, include evidence (`file:line`, script JSON, or `curl`), effect, fix, rough effort, and **what already works**.
- **Do not claim** that adding `llms.txt` or schema guarantees citations in any LLM.
- Report to the OS temp dir when long; never into the reviewed repository unless asked.

## 2. The checklist and its sources

Distinguish official vendor docs and open specs from emerging/third-party proposals.

| Check | Rule | Source |
|---|---|---|
| `llms.txt` format | Plain-text Markdown at `/llms.txt`: one required H1, recommended blockquote summary, optional notes, zero or more H2 sections of - `[Title](URL)`: description bullets; optional `## Optional` section for secondary context. Serve as `text/plain; charset=utf-8` (bare `text/plain` causes browser mojibake on accents and dashes) | [llmstxt.org](https://llmstxt.org/) |
| Google AI features | No special AI markup required; pages must be indexed, snippet-eligible, and satisfy normal Search technical requirements. Google Search ignores `llms.txt` (neither helps nor hurts ranking/AI Overviews) | [developers.google.com/search/docs/appearance/ai-features](https://developers.google.com/search/docs/appearance/ai-features) |
| Google-Extended | Control token (not a standalone crawler) for Gemini model training and non-Search grounding. Does **not** remove a site from AI Overviews or AI Mode in Search | [developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers](https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers) |
| OpenAI crawlers | Separate bots: `GPTBot` (training), `OAI-SearchBot` (ChatGPT search indexing), `ChatGPT-User` (user-triggered fetch; standard `robots.txt` may not block all user fetches) | [platform.openai.com/docs/gptbot](https://platform.openai.com/docs/gptbot) |
| Anthropic crawlers | Separate bots: `ClaudeBot` (training), `Claude-SearchBot` (search indexing), `Claude-User` (user-directed fetch) | [support.claude.com/en/articles/8896518](https://support.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler) |
| Applebot-Extended | Control token (not a standalone crawler) opting out of Apple Intelligence foundation-model training without removing Spotlight/Siri web search | [support.apple.com/en-us/119829](https://support.apple.com/en-us/119829) |
| Perplexity crawlers | `PerplexityBot` (search indexing & citations) and `Perplexity-User` (on-demand user fetch) | [docs.perplexity.ai/guides/bots](https://docs.perplexity.ai/guides/bots) |
| `llms.txt` adoption | Optional emerging convention; third-party surveys put real adoption under ~10% of top sites as of late 2026 | [llmsmarketing.com report](https://llmsmarketing.com/report/llm-crawler-access-llms-txt-2026/) (third-party survey) |
| Structured data | JSON-LD must match visible content; use for entity clarity (`Organization`, `Person`, `SoftwareApplication`, `Product`, `Article`), not as a guaranteed citation hack | [developers.google.com/search/docs/appearance/structured-data/search-gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery) |
| Content Signals | Cloudflare `Content-Signal` comments/directives in `robots.txt` are advisory; verify `User-agent:` directives also exist (bare comment blocks omit crawl rules) | [contentsignals.org](https://contentsignals.org/) (emerging proposal) |

Thresholds the script uses (all heuristic proxies, tune per site):
- `llms.txt` size > 50 KB warns (bloat defeats a curated index; put bulk in `llms-full.txt`).
- Raw-HTML body text < 50 words on an indexable root page warns/flags a potential client-JS-only shell.

## 3. The script

```bash
python3 skills/quality/aeo-reviewer/scripts/audit_aeo.py <site-dir>
```

`<site-dir>` is the built output directory containing `index.html` (plus optional `llms.txt`, `llms-full.txt`, `robots.txt`, subpages, and `.md` mirrors). For subpath-hosted sites (e.g. `dist/fe/2027/`), pass the subpath directory and verify origin-root `/robots.txt` and `/llms.txt` separately via live probes.

Prints one JSON object:
- `llms`: presence, `html`, `size_bytes`, `line_count`, `h1_count`, `h1_text`, `has_blockquote`, `h2_sections`, `link_count`, `relative_links`, `duplicate_links`, `broken_local_links`, `placeholder_links`, `canonical_host_mismatch`
- `llms_full`: presence, `html`, `size_bytes`, `h1_count`, `placeholder_links`
- `robots`: `present`, `html`, `has_user_agent`, `has_content_signals`, `disallow_all_default`, `ai_bots` (per-bot category, rule, source)
- `pages`: root + subpages (skipping `404.html`, `404/index.html`, and `noindex` pages) with `raw_word_count`, `has_main`, `has_article`, `h1_count`, `heading_skips`, `has_time_datetime`, `jsonld_types`, `jsonld_invalid`, `has_same_as`, `has_author`, `has_date_published`, `has_date_modified`, `llms_alternate_link`
- `flags`: `{level: defect|warn|gap, code, detail}` (plus `page` when on a subpage), sorted defects first; `flag_counts`

Exit codes: `0` no defects, `1` at least one defect, `2` usage or read error.
Stdlib only; no network. Tests: `python3 -m unittest discover -s tests` from the skill directory.

## 4. Live probes

Run these against the live origin root when a host exists:

```bash
# llms.txt and llms-full.txt: check status, content-type (must not be text/html; expect charset=utf-8), and first lines
for p in /llms.txt /llms-full.txt /robots.txt; do
  printf '=== %s ===\n' "$p"
  curl -sS -o /tmp/aeo_probe -w '%{http_code} %{content_type}\n' "https://HOST$p"
  head -n 12 /tmp/aeo_probe
done
rm -f /tmp/aeo_probe

# Check a markdown mirror linked from llms.txt (replace URL)
curl -sSIL "https://HOST/docs/quickstart.md" | grep -iE '^(HTTP/|content-type:|x-robots-tag:)'

# Confirm missing paths return a real 404, not a 200 SPA shell
curl -sS -o /dev/null -w '%{http_code}\n' https://HOST/definitely-missing-aeo-probe

# Confirm raw HTML without JS carries real text (not an empty mount node)
curl -sS https://HOST/ | grep -oiE '<h1[^>]*>.*</h1>|<main[^>]*>' | head -n 5
```

If an edge WAF/bot-protection layer returns `403` or a JS challenge for normal `curl`, record it as "blocked/challenged for automated fetch; not bypassed" rather than guessing the body.

## 5. Templates

### Minimal `llms.txt`

```markdown
# Site or Product Name

> One-paragraph summary stating what the site is, who it serves, and the core facts an agent should know.

Optional short context (audience, language, canonical domain, update cadence).

## Documentation
- [Overview](https://acme.dev/docs/overview.md): What the product does and key concepts
- [Quickstart](https://acme.dev/docs/quickstart.md): Minimal setup from zero to working example

## Core Pages
- [Pricing](https://acme.dev/pricing): Plans and limits
- [About](https://acme.dev/about): Company, team, and contact details

## Optional
- [Changelog](https://acme.dev/changelog.md): Release history and version notes
```

### `robots.txt` policy: allow search & user fetch, block model training

```text
User-agent: *
Allow: /

# Model training opt-out
User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Google-Extended
Disallow: /

User-agent: Applebot-Extended
Disallow: /

# AI search indexing and user-directed retrieval
User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: Claude-User
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Perplexity-User
Allow: /

Sitemap: https://acme.dev/sitemap.xml
```

Switch training bots to `Allow: /` if the owner wants full training inclusion, or add `Disallow: /` on search/user bots if the owner wants full opt-out. Never ship a `robots.txt` without at least one `User-agent:` directive.

## 6. Triage before reporting

- **Intentional absence of `llms.txt`**: report as `gap` (optional), never `defect`. Do not pressure a small single-page app or private dashboard to add one unless public discoverability matters.
- **No stated AI-crawler policy**: report the effective matrix neutrally and ask the owner to pick a stance (allow all, block training only, or block all). Do not mark `unspecified` as a defect.
- **Subpath-hosted site**: `robots.txt` and `llms.txt` belong at the origin root, not under `/subpath/`. Check the origin root live before calling them missing.
- **Cloudflare managed `robots.txt` / Content Signals**: compare local `dist/robots.txt` with live `/robots.txt`; Cloudflare can prepend Content Signals comments or override the file at the edge.
- **Internal or authenticated apps**: pages behind sign-in are out of scope for public AEO; state the exclusion clearly.
- **Build-time generation**: endpoints like Astro's `src/pages/llms.txt.ts` emit `dist/llms.txt` only during build (often gated by `SITE_URL`). Check the build script before reporting a gap.

## 7. Worked example: `llms.txt` before and after

Before - two H1s, placeholder host, relative link, no descriptions:

```markdown
# Acme
# Docs
- [Start](/start)
- [API](https://api.example/docs)
```

After - single H1, blockquote summary, H2 section, absolute canonical URLs with descriptions:

```markdown
# Acme

> Acme builds weatherproof industrial sensors for cold-climate sites.

## Documentation
- [Quickstart](https://acme.dev/docs/quickstart.md): Install and calibrate your first sensor
- [API Reference](https://acme.dev/docs/api.md): REST endpoints, auth, and webhook payloads
```
