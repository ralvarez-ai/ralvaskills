# Serving a Web App from the API Process

Companion to [SKILL.md §16](SKILL.md#16-serving-a-web-app-from-the-api-process).

Default to serving a single backend and its built SPA from the same process and origin. A separate nginx sidecar is justified only by a concrete requirement, not by habit.

## When to serve from the API process

- One backend, one small SPA, no independent asset release, and an edge proxy (Traefik/ingress/load balancer) already terminates TLS and routes the host.
- Embed the built assets (`go:embed`, package data, bundled resources) or load a configured directory, so one binary/container serves the API and the UI.

## When to keep a reverse proxy or static server

- One origin fronts multiple upstreams.
- The site is static-only with no backend.
- Assets are large or change independently of the backend.
- You need features you would otherwise reimplement: TLS/HTTP2/HTTP3, WAF/rate limiting, request buffering, CDN cache keys, detailed access logs, or edge rewrites.

A gateway for multiple services is routing, not an nginx sidecar for one SPA.

## Static handler rules

- Hashed asset paths (`/assets/*`) get `Cache-Control: public, max-age=31536000, immutable`; `index.html` gets `no-cache` so a deploy appears on the next load.
- Serve an existing file; for any other `GET`/`HEAD` client route fall back to `index.html`. Never fall back to HTML under the API prefix (`/v1/`, or any API path the server owns): an unknown API route is a real `404` problem response, never `200` HTML.
- Reject path traversal; only `GET`/`HEAD` serve static content (other methods are `404`/`405`).
- Pre-compress text assets once at startup where practical, or let the edge proxy compress; set `X-Content-Type-Options: nosniff` and the same security headers on HTML responses.
- Keep the health endpoint on the API process; one process and one port replace the sidecar plus a proxy-health container.

## Build and deploy

- Build the frontend before compiling/embedding the backend (`COPY --from=web-build` in Docker, or a `web:embed` task before `go build`).
- Keep a placeholder directory so a backend-only build still compiles and reports a clear 503 when no UI was embedded.
- Delete the sidecar service, its config and its port mapping when migrating; update healthchecks and the public port to the backend port.

## Same-origin effects

- No CORS preflight between UI and API; relative API paths work in production.
- Keep a dev-server proxy (`vite`/`next dev`) for local development only; it is not a production requirement.
- Do not bake API keys into the bundle: same-origin does not replace authentication.
- Edge TLS/redirects still belong at the gateway.

## Language fit

- Compiled backends with file embedding make this cheap.
- A blocking thread-per-connection server (stdlib HTTP handlers, sync workers) can serve a small internal SPA, but for public or large static traffic prefer an async server or a real static proxy.
