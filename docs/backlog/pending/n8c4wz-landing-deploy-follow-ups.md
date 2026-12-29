---
title: 'Landing deploy follow-ups'
priority: p2
section: landing
topics:
    - deploy
    - cloudflare
    - cleanup
---
Left after the landings went live on Workers (2026-11-07):

Per-repo bullets moved on 2026-11-24: `ralvapass`, `ralvasend`, `ralvafi`, `ralvagym`, `ralvadocket`, `ralvarez.dev` and `kaucrow` each carry their own item now. What is left here:

- **Gate against the real URL:** `verify.mjs` was only run against the local `dist`, never against the live hosts. Run it (or a smoke check) against `rsk`, `fi`, `pass`, `send`, `gym`, `docket` on `.ralva.dev`.
- **Workflows:** to deploy from GitHub, the `deploy-site.yml` files read the token, not `CLOUDFLARE_API_TOKEN_FILE`; not proven with `act` (this repo's `task ci:local`). The per-repo variables and secrets are now in each repo's own item.
- **Tokens:** `ralva-dev-workers`, `ralvarez-dev-workers`, `kaucrow-dev-workers` (in `~/Secrets/personal/cloudflare/workers`, mode 0600) still carry Pages permissions from before; trim to Workers Scripts, Workers Routes and DNS on their zone. The DDNS token can drop `ralvarez.dev`.

- **Registry host on the page:** `VITE_REGISTRY_HOST` (CI: the repository variable `REGISTRY_HOST`, now `skills.ralva.dev`) is required by the rsk build. Set the same variable wherever the landing is built outside this machine.
- **Local commits not pushed:** `1798c8d` (the refreshed `rsk.lock`) is committed here and not pushed; v3.6.0 and everything before it is on `origin`.

Done when each bullet is closed or consciously dropped.

Update 2026-12-26: corrected the local `CLOUDFLARE_API_TOKEN_FILE` path in gitignored `site/.env`, rebuilt with `SITE_URL=https://rsk.ralva.dev` and `VITE_REGISTRY_HOST=skills.ralva.dev`, and deployed `ralvaskills` to `rsk.ralva.dev` (Worker version `149a2558-3044-415c-a9d0-70372ded0ba4`) with the updated pipe title (`rsk | your agent asks, you approve, rsk installs`) and Level-2 showcases.

Update 2026-12-29: the "local commits not pushed" bullet is stale: `1798c8d` has long been superseded and `main` is now only 1 ahead of `origin/main` (`dbe10c3`). The real-URL `verify.mjs`, the GitHub workflow proof and the token-permission bullets remain open; the duplicate/incorrect `og:image` is tracked in `ralvaskills#yfk42z`.
