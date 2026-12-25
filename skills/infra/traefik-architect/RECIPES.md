# Traefik Recipes

Reference skeletons for [SKILL.md](SKILL.md). Replace `<base>` and `<ip>` with the machine's values; nothing here is specific to one host.

## 1. Proxy compose (one per machine)

```yaml
name: proxy
services:
  traefik:
    image: traefik:v3.8
    restart: unless-stopped
    security_opt: [no-new-privileges:true]
    command:
      - --providers.docker.endpoint=tcp://socket-proxy:2375
      - --providers.docker.exposedbydefault=false
      - --providers.docker.network=proxy
      - --entrypoints.web.address=:80
      - --entrypoints.metrics.address=:8082
      - --api.dashboard=false
      - --metrics.prometheus=true
      - --metrics.prometheus.entryPoint=metrics
      # Behind a tunnel/CDN/LB, trust explicit proxy CIDRs (never insecure=true):
      # - --entrypoints.websecure.forwardedHeaders.trustedIPs=10.0.0.0/8,172.16.0.0/12
    ports:
      - "127.0.0.1:80:80"
      # Expose metrics only on loopback or scrape over an internal monitoring network:
      - "127.0.0.1:8082:8082"
    networks: [proxy, socket]
    depends_on: [socket-proxy]
  socket-proxy:
    image: tecnativa/docker-socket-proxy
    restart: unless-stopped
    security_opt: [no-new-privileges:true]
    environment:
      CONTAINERS: 1
      POST: 0
    volumes: ["/var/run/docker.sock:/var/run/docker.sock:ro"]
    networks: [socket]
networks:
  proxy: { name: proxy }
  socket: { internal: true }
```

- Bind `ports` to the machine's private IP instead of `127.0.0.1` to serve other hosts on the LAN or VPN; never expose `:8082` publicly.
- The `socket` network is `internal`, so the socket proxy has no route out. **Warning:** `CONTAINERS=1` exposes every container's `Env` array host-wide via the Docker API - keep secrets out of env vars (use `*_FILE` / Compose `secrets:`).
- Pin images by digest in production and refresh with Renovate.

## 2. Routed service (no `ports:`, no `container_name:`)

```yaml
services:
  grafana:
    image: grafana/grafana
    networks: [proxy, default]
    labels:
      - traefik.enable=true
      - traefik.http.routers.monitoring-grafana.rule=Host(`grafana.${BASE_DOMAIN}`)
      - traefik.http.routers.monitoring-grafana.entrypoints=web
      - traefik.http.services.monitoring-grafana.loadbalancer.server.port=3000
      - traefik.http.services.monitoring-grafana.loadbalancer.healthcheck.path=/api/health
networks:
  proxy: { external: true }
```

Omitting `container_name:` lets Compose scale replicas and perform zero-downtime recreates; prefix router/service names with `<project>-<service>` to stay globally unique. For plaintext HTTP/2 gRPC backends behind TLS termination, also set `traefik.http.services.<name>.loadbalancer.server.scheme=h2c`.

`.env` per machine: `BASE_DOMAIN=localhost` on a laptop, `BASE_DOMAIN=<machine>.<domain>` on a server.

## 3. HTTPS with a wildcard certificate (DNS challenge)

Add to the Traefik `command`:

```yaml
- --entrypoints.websecure.address=:443
- --entrypoints.web.http.redirections.entrypoint.to=websecure
- --entrypoints.web.http.redirections.entrypoint.scheme=https
- --entrypoints.websecure.http.tls.certresolver=le
- --entrypoints.websecure.http.tls.domains[0].main=<machine>.<domain>
- --entrypoints.websecure.http.tls.domains[0].sans=*.<machine>.<domain>
- --certificatesresolvers.le.acme.email=ops@example.com
- --certificatesresolvers.le.acme.dnschallenge.provider=cloudflare
- --certificatesresolvers.le.acme.storage=/acme/acme.json
- --providers.file.filename=/etc/traefik/dynamic.yaml
```

Add port `443`, secret, volume, and top-level declarations to the Traefik compose file:

```yaml
services:
  traefik:
    ports:
      - "127.0.0.1:80:80"
      - "127.0.0.1:443:443"
    environment:
      CF_DNS_API_TOKEN_FILE: /run/secrets/dns_token
    secrets: [dns_token]
    volumes:
      - acme:/acme
      - ./dynamic.yaml:/etc/traefik/dynamic.yaml:ro
secrets:
  dns_token:
    file: ${SECRETS_DIR}/cloudflare/dns-token
volumes:
  acme: {}
```

Minimal `/etc/traefik/dynamic.yaml` enforcing TLS 1.2+ and baseline security headers:

```yaml
tls:
  options:
    default:
      minVersion: VersionTLS12
http:
  middlewares:
    sec-headers:
      headers:
        stsSeconds: 31536000
        stsIncludeSubdomains: true
        contentTypeNosniff: true
        frameDeny: true
        referrerPolicy: strict-origin-when-cross-origin
```

Ensure `acme.json` stays mode `0600`. Routed services use `entrypoints=websecure`, attach `middlewares=sec-headers@file` where appropriate, and need no per-service certificate label. Other DNS providers use their own variable names; the `_FILE` suffix works for any of them.

## 4. Lab and test patterns

```sh
docker compose -p lab-foo up -d        # isolated project name
docker compose -p lab-foo down -v      # removes only this lab
docker compose -p lab-foo port db 5432 # the host port Docker chose
```

For a host process that must reach a service, publish to loopback with a Docker-chosen port: `ports: ["127.0.0.1::5432"]`.

## 5. Reaching a remote machine with no DNS

```sh
ssh -L 8080:localhost:80 <host>
```

Then open `http://grafana.localhost:8080`. The laptop resolves `*.localhost` to itself, the tunnel carries the request, and the remote Traefik routes by name. Use a local port above 1024.

## 6. Auditing fixed ports

```sh
ss -ltn                                       # live listeners
docker ps -a --format '{{.Names}} {{.Ports}}' # published by existing containers
docker compose config --format json --profile '*' # claims in a compose file
sysctl net.ipv4.ip_local_port_range           # the ephemeral range to stay out of
```

A stack taken down with `docker compose down` leaves no container, so only its compose file still records its ports. Keep the allocation list in version control and treat it as the source of claims; use the live listing only to find listeners nobody claimed.
