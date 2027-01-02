# aeo-reviewer (digest)
AEO and llms.txt audit of static and marketing sites on the built dist plus live probes: llms.txt/llms-full.txt spec checks, AI-crawler robots.txt policies, raw-HTML extractability, entity/provenance signals; ranked report with sources.
## Always-on rules
- Propose, never edit; every finding has evidence (script output, curl, or file:line).
- Audit the built dist, not the source; never audit a stale build.
- Separate specs from hype: Google Search ignores llms.txt, so absence is a gap (optional), never a defect. Never promise citations or rankings.
- An SPA fallback serving HTML with 200 for /llms.txt, /llms-full.txt, or /robots.txt is a defect.
- llms.txt format (llmstxt.org): one H1, blockquote summary, optional context, H2 sections with - `[Title](URL)`: description bullets; serve with `Content-Type: text/plain; charset=utf-8` (bare `text/plain` garbles accents/dashes in browsers); absolute URLs, no placeholder hosts, no broken local links, keep concise (warn >50 KB).
- AI-crawler policy is an owner decision: distinguish training (GPTBot, ClaudeBot), control tokens (Google-Extended, Applebot-Extended - do NOT opt out of AI Overviews or Siri/Spotlight), search indexing (OAI-SearchBot, Claude-SearchBot, PerplexityBot), and user fetch (ChatGPT-User, Claude-User, Perplexity-User).
- Check raw-HTML extractability: many AI retrieval bots skip client JS, so indexable pages need core content in raw HTML plus clean headings and landmarks.
- Check provenance: JSON-LD matching visible content, sameAs, author, datePublished/dateModified, and visible time[datetime].
- Check markdown mirrors for text/markdown or text/plain content-type and make sure noindex/private routes stay out of llms.txt.
- Say what was not checked.
## Hard constraints
- Never claim AI visibility gains or citation guarantees from llms.txt or schema alone.
- Never edit the site during a review.
Invoke the full skill when: asked to audit AEO, answer-engine readiness, AI-crawler access, or llms.txt.
Full guide: invoke the aeo-reviewer skill.
