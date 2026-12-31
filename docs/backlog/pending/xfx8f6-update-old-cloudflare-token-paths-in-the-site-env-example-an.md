---
title: Update old Cloudflare token paths in the site env example and secrets skill
priority: p3
section: tech-debt
topics:
    - secrets
    - tech-debt
---
Cloudflare tokens moved to `$SECRETS_DIR/personal/cloudflare/api-tokens/` (dns, redirects, tunnels, workers), but `site/.env.example` still points at `~/Secrets/personal/cloudflare/workers/<token-file>` and `skills/infra/secrets-architect/SKILL.md` still shows `LoadCredential=ddns-token:%h/Secrets/cloudflare/dns/ddns` (missing both `personal/` and `api-tokens/`).

Update both to the current layout (`personal/cloudflare/api-tokens/workers/...` and `personal/cloudflare/api-tokens/dns/ddns`), and grep the rest of the skills/site templates for old `cloudflare/{dns,workers,tunnels}` paths.

Done when no tracked skill or template references the old paths.
