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

Update 2026-12-26: `cd site && node --env-file=.env scripts/deploy.mjs` is blocked (exit 2) because neither `/home/ralvarezdev/Secrets/cloudflare/workers/ralva-dev-workers` (configured in `site/.env`) nor `/home/ralvarezdev/Secrets/personal/cloudflare/workers/ralva-dev-workers` (documented in `site/.env.example`) exists on disk. `site/dist/` is built and verified (`ALL CLEAN` on port `4329` mirror) for `https://rsk.ralva.dev` with the pipe title (`rsk | your agent asks, you approve, rsk installs`).
