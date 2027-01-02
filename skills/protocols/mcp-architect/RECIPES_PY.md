# MCP Recipes - Python (official `mcp` / FastMCP)

Python reference implementations for [SKILL.md](SKILL.md) using the official `mcp` package (`mcp.server.fastmcp.FastMCP`). See [RECIPES.md](RECIPES.md) for the index and language-neutral specs, and [RECIPES_GO.md](RECIPES_GO.md) for Go.

## Tool - Python (FastMCP)

```python
# server.py
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

mcp = FastMCP("acme-shop", instructions="Operations on the Acme shop catalog.")


class SearchProductsArgs(BaseModel):
    query: str = Field(..., min_length=1, description="Free-text search over product titles")
    limit: int = Field(20, ge=1, le=100, description="Max results")


@mcp.tool(
    title="Search products",
    annotations={"readOnlyHint": True, "openWorldHint": False, "idempotentHint": True},
)
async def search_products(args: SearchProductsArgs) -> list[dict]:
    """Search the product catalog by title. Read-only; safe to call repeatedly."""
    # ... call into your service layer ...
    return [{"id": "sku-1", "title": "Widget", "price_cents": 1999}]
```

Notes:

- The function docstring becomes the tool `description` - the most important field for model selection.
- `annotations` map to the MCP spec's `ToolAnnotations`. Set them explicitly.
- Returning a list/dict auto-serializes to a JSON `content[]` block. Pydantic validation errors auto-convert to tool errors with `isError: true`.

## Structured tool output - Python

```python
from pydantic import BaseModel

class Product(BaseModel):
    id: str
    title: str
    price_cents: int

@mcp.tool(title="Search products")
async def search_products(query: str, limit: int = 20) -> list[Product]:
    # Returning Pydantic models populates structuredContent and emits a JSON
    # fallback in content[] automatically - both channels in one return.
    return [Product(id="sku-1", title="Widget", price_cents=1999)]
```

### Mixed unstructured blocks - hand-rolled `content[]`

When you need image/audio/resource_link blocks alongside text - no `outputSchema`, just `content[]`.

```python
from mcp.types import (
    TextContent, ImageContent, EmbeddedResource, ResourceLink,
    CallToolResult, TextResourceContents,
)

@mcp.tool(title="Render chart")
async def render_chart(query: str) -> CallToolResult:
    png_b64 = await render_to_png(query)
    return CallToolResult(content=[
        TextContent(type="text", text=f"Rendered {query}: 7-day trend +12%."),
        ImageContent(type="image", data=png_b64, mimeType="image/png"),
        ResourceLink(type="resource_link", uri="acme://reports/weekly-2026-W21",
                     name="Full weekly report", mimeType="text/markdown"),
        EmbeddedResource(type="resource", resource=TextResourceContents(
            uri="acme://queries/chart.sql",
            mimeType="text/x-sql",
            text="SELECT date, value FROM metrics WHERE ...",
        )),
    ])
```

## Resource + template + subscription - Python

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("acme-shop")

@mcp.resource("acme://catalog/categories", mime_type="application/json")
async def categories() -> dict:
    return {"categories": ["widgets", "gizmos"]}

# Template - clients can read acme://catalog/product/{sku}
@mcp.resource("acme://catalog/product/{sku}", mime_type="application/json")
async def product(sku: str) -> dict:
    p = await load_product(sku)
    if p is None:
        raise FileNotFoundError(sku)   # -> JSON-RPC -32602 Resource not found (moved off -32002 in spec 2026-07-28)
    return p.model_dump()
```

Subscriptions are managed by FastMCP automatically when enabled in the server constructor; emit changes via `mcp.send_resource_updated(uri)`.

## Streamable HTTP server - Python

```python
# main.py - `python main.py` listens on :8000
import uvicorn
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("acme-shop")  # spec 2026-07-28: always stateless - no session flag to set
# ... register tools / resources / prompts ...

# FastMCP exposes a Starlette app at .streamable_http_app()
app = mcp.streamable_http_app()  # mounts /mcp endpoint (POST only - no session GET/DELETE)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Every request is independent and can be routed to any replica by round-robin LB. `Mcp-Method`, `Mcp-Name`, and `MCP-Protocol-Version` headers are handled by the SDK. For cross-call state, use explicit handles; for mid-call user/LLM input, return `InputRequiredResult` (see [TRANSPORT.md](TRANSPORT.md#8-request-model---the-stateless-core)).

## stdio server - Python

```python
# entrypoint declared as a console script in pyproject.toml
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("acme-local")
# ... register tools ...

if __name__ == "__main__":
    mcp.run()   # defaults to stdio transport
```

## OAuth 2.1 middleware - Python

Pure ASGI middleware (never `BaseHTTPMiddleware`, which breaks SSE streaming). See [AUTH.md](AUTH.md) and [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md) for policy.

```python
import asyncio
import jwt
from starlette.responses import JSONResponse


class BearerAuthMiddleware:
    def __init__(
        self,
        app,
        *,
        issuer: str,
        audience: str,
        jwks_client: jwt.PyJWKClient,
        required_scope: str,
        resource_metadata_url: str,
    ):
        self.app = app
        self.issuer = issuer
        self.audience = audience
        self.jwks = jwks_client
        self.required_scope = required_scope
        self.www_auth = f'Bearer resource_metadata="{resource_metadata_url}"'

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["path"] == "/.well-known/oauth-protected-resource":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", ()))
        raw_auth = headers.get(b"authorization", b"").decode("latin-1")
        scheme, sep, token = raw_auth.partition(" ")
        if scheme.lower() != "bearer" or not sep or not token:
            resp = JSONResponse(
                {"error": "invalid_token"},
                status_code=401,
                headers={"WWW-Authenticate": self.www_auth},
            )
            await resp(scope, receive, send)
            return

        try:
            key = await asyncio.to_thread(self.jwks.get_signing_key_from_jwt, token)
            claims = jwt.decode(
                token,
                key.key,
                algorithms=["RS256"],
                issuer=self.issuer,
                audience=self.audience,  # RFC 8707 enforcement
                options={"require": ["exp", "sub", "iss", "aud"]},
            )
        except jwt.PyJWTError:
            resp = JSONResponse(
                {"error": "invalid_token"},
                status_code=401,
                headers={"WWW-Authenticate": self.www_auth},
            )
            await resp(scope, receive, send)
            return

        scopes = set(str(claims.get("scope", "")).split())
        if self.required_scope not in scopes:
            resp = JSONResponse(
                {"error": "insufficient_scope"},
                status_code=403,
                headers={"WWW-Authenticate": f'{self.www_auth}, error="insufficient_scope"'},
            )
            await resp(scope, receive, send)
            return

        scope.setdefault("state", {})["user"] = claims["sub"]
        await self.app(scope, receive, send)
```

## Testing - in-process (Python)

```python
import pytest
from mcp.shared.memory import create_connected_server_and_client_session
from server import mcp

@pytest.mark.asyncio
async def test_search_products():
    async with create_connected_server_and_client_session(mcp._mcp_server) as (client, _):
        result = await client.call_tool("search_products", {"query": "widget", "limit": 5})
        assert not result.isError
        assert len(result.structuredContent) >= 1
```

## Client quick reference - Python

```python
from mcp.client.streamable_http import streamablehttp_client
from mcp import ClientSession

async with streamablehttp_client("https://mcp.example.com/mcp",
                                  headers={"Authorization": f"Bearer {token}"}) as (read, write, _):
    async with ClientSession(read, write) as session:
        # No session.initialize() handshake - spec 2026-07-28 is stateless.
        # Client identity/capabilities ride in _meta on every call; the SDK sets this.
        tools = await session.list_tools()
        result = await session.call_tool("search_products", {"query": "widget"})
```

## SSRF guard - Python

Disable automatic redirects (`follow_redirects=False` or re-validate every `301`/`302`/`303`/`307`/`308` hop with `assert_safe_url`), and pin the validated IP at connect/dial time to close DNS-rebinding TOCTOU windows.

```python
import ipaddress
import socket
from urllib.parse import urlparse


def assert_safe_url(url: str, *, allowed_hosts: set[str] | None = None) -> list[str]:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"scheme not allowed: {parsed.scheme}")
    host = (parsed.hostname or "").strip()
    if not host:
        raise ValueError("missing host")
    if allowed_hosts is not None and host.lower() not in {h.lower() for h in allowed_hosts}:
        raise ValueError(f"host not in allowlist: {host}")

    resolved: list[str] = []
    for family in (socket.AF_INET, socket.AF_INET6):
        try:
            infos = socket.getaddrinfo(host, None, family, type=socket.SOCK_STREAM)
        except socket.gaierror:
            continue
        for *_, sockaddr in infos:
            addr = ipaddress.ip_address(sockaddr[0])
            if isinstance(addr, ipaddress.IPv6Address) and addr.ipv4_mapped is not None:
                addr = addr.ipv4_mapped  # block ::ffff:127.0.0.1, ::ffff:169.254.169.254
            if not addr.is_global:
                # Rejects 0.0.0.0/8, 100.64.0.0/10, RFC 1918, loopback, link-local/IMDS, ::/128, fc00::/7, fe80::/10
                raise ValueError(f"host resolves to non-global range: {addr}")
            resolved.append(str(addr))
    if not resolved:
        raise ValueError(f"host failed to resolve: {host}")
    return resolved
```
