# traefik-architect digest

Traefik v3 and Compose v2 standards for routing web services by name and keeping host ports from colliding.

## Always-on rules

- One Traefik per machine on a shared external `proxy` network; it publishes only 80 (and 443 with TLS).
- `providers.docker.exposedbydefault=false`; only `traefik.enable=true` containers are routed.
- Routed services have no `ports:` and no hardcoded `container_name:` (blocks scaling/recreate). Name routers, services, and middlewares `<project>-<service>`.
- Rule ``Host(`<service>.${BASE_DOMAIN}`)``; set `loadbalancer.server.port` explicitly (and `loadbalancer.server.scheme=h2c` for gRPC plaintext HTTP/2 backends). `BASE_DOMAIN` lives in the untracked `.env`, never in a tracked compose file.
- Docker `HEALTHCHECK` makes Traefik drop `starting`/unhealthy containers with `404`/`503`; set `start_period` or `loadbalancer.healthcheck.path=/healthz`.
- Names: `*.localhost` locally (SSH `-L` to reach a remote one), a per-machine wildcard `*.<machine>.<domain>` for stable names. Avoid `.local`, `.dev`, `.app`. A wildcard covers one label; never wildcard the apex.
- Environments share the base and differ in the name: `<service>.<base>` prod, `<service>-dev.<base>` dev (same label, so one wildcard covers both); dev labels in an opt-in `compose.proxy.yaml` override.
- Wildcard HTTPS through the DNS challenge (`acme.json` mode `0600`); the API token is passed by file, never inline. Set TLS `minVersion: VersionTLS12` + security headers middleware.
- Bind the proxy to a private interface; set `forwardedHeaders.trustedIPs` behind tunnels/LBs (never `insecure=true`); add `security_opt: [no-new-privileges:true]`.
- Use a socket proxy (`POST=0`, `internal: true`), not the raw Docker socket, on shared hosts. Remember `CONTAINERS=1` exposes every container's `Env` host-wide - keep secrets out of env vars.
- Proxy HTTP(S) only. TCP/UDP services keep fixed ports.
- Fixed ports: one flat list per machine, unique per `(machine, port, protocol)`, outside the ephemeral range (`net.ipv4.ip_local_port_range`). Claimed but not listening is dormant, not free.
- Labs publish nothing, use `-p lab-<name>`, and let Docker or the OS pick ports.

## Hard constraints

- Never publish `ports:` on a service that is also routed by label.
- Never run two proxies on 80/443.
- Never mount the Docker socket into an internet-facing proxy.
- Never add an internal hostname to a public tunnel.
- Never treat "not listening" as "free".

Invoke the full skill when: adding a proxy, routing a service by name, choosing domain names or DNS records, setting up HTTPS, or fixing a port collision.

Full guide: invoke the traefik-architect skill.
