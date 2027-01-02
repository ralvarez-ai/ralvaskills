# MCP Recipes - Go (official `go-sdk`)

Go reference implementations for [SKILL.md](SKILL.md) using `github.com/modelcontextprotocol/go-sdk`. See [RECIPES.md](RECIPES.md) for the index and language-neutral specs, and [RECIPES_PY.md](RECIPES_PY.md) for Python.

## Tool - Go (official SDK)

```go
// server.go
package main

import (
    "context"
    "github.com/modelcontextprotocol/go-sdk/mcp"
)

type SearchProductsArgs struct {
    Query string `json:"query" jsonschema:"required,minLength=1,description=Free-text search over product titles"`
    Limit int    `json:"limit,omitempty" jsonschema:"minimum=1,maximum=100,default=20"`
}

type Product struct {
    ID         string `json:"id"`
    Title      string `json:"title"`
    PriceCents int    `json:"price_cents"`
}

func searchProducts(ctx context.Context, req *mcp.CallToolRequest, args SearchProductsArgs) (
    *mcp.CallToolResult, []Product, error,
) {
    // Business logic - return (result, structuredOutput, err)
    products := []Product{{ID: "sku-1", Title: "Widget", PriceCents: 1999}}
    return nil, products, nil
}

func register(s *mcp.Server) {
    mcp.AddTool(s, &mcp.Tool{
        Name:        "search_products",
        Title:       "Search products",
        Description: "Search the product catalog by title. Read-only; safe to call repeatedly.",
        Annotations: &mcp.ToolAnnotations{
            ReadOnlyHint:   true,
            IdempotentHint: true,
            OpenWorldHint:  new(false), // Go 1.26+; or func boolPtr(b bool) *bool { return &b }
        },
    }, searchProducts)
}
```

Notes:

- `mcp.AddTool[In, Out]` derives the input JSON schema from `In` (struct tags) and the structured-output schema from `Out`.
- Returning `(nil, structuredValue, nil)` populates `structuredContent` and emits a `content[]` JSON text fallback automatically.
- For tool-level failures (bad input, downstream 404), return `(&mcp.CallToolResult{IsError: true, Content: [...]}, zeroOut, nil)`. The `error` return is reserved for *protocol* failures.

## Resource + template - Go

```go
s.AddResource(&mcp.Resource{
    URI:      "acme://catalog/categories",
    Name:     "Categories",
    MIMEType: "application/json",
}, func(ctx context.Context, req *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
    raw, err := json.Marshal(map[string]any{"categories": []string{"widgets", "gizmos"}})
    if err != nil {
        return nil, err
    }
    return &mcp.ReadResourceResult{
        Contents: []*mcp.ResourceContents{{
            URI:      req.Params.URI,
            MIMEType: "application/json",
            Text:     string(raw),
        }},
    }, nil
})

s.AddResourceTemplate(&mcp.ResourceTemplate{
    URITemplate: "acme://catalog/product/{sku}",
    Name:        "Product",
    MIMEType:    "application/json",
}, readProduct)
```

## Streamable HTTP server - Go

```go
package main

import (
    "log/slog"
    "net/http"
    "time"

    "github.com/modelcontextprotocol/go-sdk/mcp"
)

func main() {
    // Build the server graph once at startup (keep handlers stateless and concurrency-safe).
    s := mcp.NewServer(&mcp.Implementation{
        Name:    "acme-shop",
        Version: "1.0.0",
    }, nil)
    register(s)

    // Spec 2026-07-28 requires Stateless: true. Passing nil leaves Stateless: false,
    // which rejects 2026-07-28 requests in go-sdk v1.9+.
    handler := mcp.NewStreamableHTTPHandler(
        func(*http.Request) *mcp.Server { return s },
        &mcp.StreamableHTTPOptions{
            Stateless: true,
            // Set JSONResponse: true if clients do not need SSE event streams.
        },
    )

    mux := http.NewServeMux()
    mux.Handle("/mcp", handler) // POST only; GET/DELETE return 405 in Stateless mode

    srv := &http.Server{
        Addr:              ":8000",
        Handler:           mux,
        ReadHeaderTimeout: 5 * time.Second,
        ReadTimeout:       30 * time.Second,
        IdleTimeout:       120 * time.Second,
        WriteTimeout:      0, // keep 0 for SSE responses; set 30s if JSONResponse: true
    }
    slog.Info("listening", "addr", srv.Addr)
    _ = srv.ListenAndServe()
}
```

Share the pre-built `*mcp.Server` across requests; `Stateless: true` creates a temporary session per request. Only construct a server per request inside `getServer` when the exposed tool set genuinely varies per request.

## stdio server - Go

```go
s := mcp.NewServer(&mcp.Implementation{Name: "acme-local", Version: "1.0.0"}, nil)
register(s)

if err := s.Run(context.Background(), &mcp.StdioTransport{}); err != nil {
    slog.Error("server exited", "err", err)
    os.Exit(1)
}
```

## OAuth 2.1 verifier - Go

Use `auth` / `oauthex` packages from the official SDK. See [AUTH.md](AUTH.md) and [rest-api-architect AUTH_PATTERNS.md](../rest-api-architect/AUTH_PATTERNS.md) for policy.

```go
import (
    "context"
    "fmt"
    "net/http"

    "github.com/modelcontextprotocol/go-sdk/auth"
    "github.com/modelcontextprotocol/go-sdk/oauthex"
)

var verifier auth.TokenVerifier = func(ctx context.Context, token string, req *http.Request) (*auth.TokenInfo, error) {
    // Delegate to a hardened JWT/JWKS verifier checking signature, exp, nbf, iss, and aud.
    // Wrap verification errors with auth.ErrInvalidToken so RequireBearerToken returns 401.
    claims, err := verifyJWT(ctx, token, "https://auth.example.com", "https://mcp.example.com")
    if err != nil {
        return nil, fmt.Errorf("%w: %v", auth.ErrInvalidToken, err)
    }
    return &auth.TokenInfo{
        UserID:     claims.Subject,
        Scopes:     claims.Scopes,
        Expiration: claims.ExpiresAt,
    }, nil
}

meta := &oauthex.ProtectedResourceMetadata{
    Resource:             "https://mcp.example.com",
    AuthorizationServers: []string{"https://auth.example.com"},
    ScopesSupported:      []string{"acme.read", "acme.write"},
}

mux.Handle("/mcp", auth.RequireBearerToken(verifier, &auth.RequireBearerTokenOptions{
    ResourceMetadataURL: "https://mcp.example.com/.well-known/oauth-protected-resource",
    Scopes:              []string{"acme.read"},
})(handler))
mux.Handle("/.well-known/oauth-protected-resource", auth.ProtectedResourceMetadataHandler(meta))
```

## Testing - in-process (Go)

```go
func TestSearchProducts(t *testing.T) {
    clientT, serverT := mcp.NewInMemoryTransports()

    server := mcp.NewServer(&mcp.Implementation{Name: "test", Version: "test"}, nil)
    register(server)
    go func() { _ = server.Run(t.Context(), serverT) }()

    client := mcp.NewClient(&mcp.Implementation{Name: "test-client", Version: "test"}, nil)
    sess, err := client.Connect(t.Context(), clientT, nil)
    require.NoError(t, err)
    t.Cleanup(func() { _ = sess.Close() })

    res, err := sess.CallTool(t.Context(), &mcp.CallToolParams{
        Name:      "search_products",
        Arguments: map[string]any{"query": "widget", "limit": 5},
    })
    require.NoError(t, err)
    require.False(t, res.IsError)
}
```

## Client quick reference - Go

```go
transport := &mcp.StreamableClientTransport{
    Endpoint:   "https://mcp.example.com/mcp",
    HTTPClient: oauthClient, // *http.Client carrying Bearer token (RFC 8707 audience)
}

client := mcp.NewClient(&mcp.Implementation{Name: "agent", Version: "1.0.0"}, nil)
sess, err := client.Connect(ctx, transport, nil)
// ... sess.ListTools, sess.CallTool, sess.ReadResource ...
```

## SSRF guard - Go

Parse with `net/url`, resolve with `net.DefaultResolver.LookupNetIP`, unwrap with `addr.Unmap()`, and reject `!addr.IsGlobalUnicast() || addr.IsPrivate() || addr.IsLoopback() || addr.IsLinkLocalUnicast() || addr.IsUnspecified()`. Use a dedicated `*http.Client` with `CheckRedirect` re-validating every hop (or returning `http.ErrUseLastResponse`) and `Transport.DialContext` that validates the dialed IP at connect time (defense against DNS rebinding).

## Schema-driven tool contracts (Go)

The Go SDK derives `inputSchema` from the `In` struct by reflection and the structured-output schema from `Out`. That is the right default for a handful of tools. Past ~10, hand-written structs drift from each other and from the API they wrap, and nothing catches it. Pipeline: JSON Schema as the source, Go types generated, tool bodies hand-written.

Worked example: `orders-api`, 40+ tools - arguments, outputs, and shared enums authored as JSON Schemas.

### Decide first: authored or derived

**Author the schemas when the tool surface is not the API surface.** An MCP tool is a curated view for a model, not an endpoint. In `orders-api`, `tenant_id` does not exist in the client types at all - it lives in the URL path and the tool resolves it from the caller's session. `list_orders` omits the API's `sort` and `include_archived`.

**Derive them when the tool is a thin pass-through** - same fields, same names, nothing added or dropped.

**Do not share MCP enums with API enums.** An MCP enum is the set a tool *accepts*; an API enum is the domain's. `create_order` takes 2 of the 9 order types the API knows. One schema listing nine values of which six error is worse than useless.

### Layout

Keep schemas at the repo root beside the OpenAPI tree, with generated Go under the module:

```
openapi/contexts/*.yaml    -> backend/internal/api/handler/*.gen.go
schema/mcpserver/*/*.json  -> backend/internal/mcpserver/schemas/*.gen.go
```

### Arguments

`github.com/atombender/go-jsonschema` generates the Go struct. Pin the version (never `@latest`):

```
go run github.com/atombender/go-jsonschema@v0.24.0 \
  -p order -o list.gen.go \
  --disable-omitzero \                  # drop the omitzero tag
  --capitalization ID \                 # tenant_id -> TenantID, not TenantId
  --struct-name-from-title \            # title -> struct name, not the filename
  --tags json                           # drop yaml/mapstructure
```

Add `--only-models` only when nothing deserializes these types outside the SDK - see below.

- **`--struct-name-from-title` is not optional.** Without it the type is named after the *file* (`ListJson`, `ListArgumentsJson`). Every schema needs a `title`.
- Commit the generated `DO NOT EDIT` file so `go build` works without the generator, and add a check task that regenerates and diffs.

#### `--only-models`: decide by who deserializes the struct

The default emits a custom `UnmarshalJSON` per enum enforcing `required`, `minimum`, and the enum set:

```go
func (j *Req) UnmarshalJSON(value []byte) error {
    if _, ok := raw["name"]; raw != nil && !ok {
        return fmt.Errorf("field name in Req: required")
    }
    ...
    if plain.N != nil && 5 > *plain.N {
        return fmt.Errorf("field %s: must be >= %v", "n", 5)
    }
```

`--only-models` removes all of it (`n: 3` against `minimum: 5` then deserializes cleanly):

| Who unmarshals the struct | Flag | Why |
|---|---|---|
| Only `mcp.AddTool` | `--only-models` | The SDK already validates input against the `inputSchema` derived from this same schema. |
| Also a CLI, a test, a config loader | omit it | There it is the only validation, and dropping it silently accepts bad data. |

The flag also removes a duplicate type: without it, a shared enum referenced from a consumer file yields a *third* type named after that consumer's filename (`usea.json` -> `UseADialect`). If you cannot use `--only-models`, give each enum its own file so the derived name cannot collide.

### Outputs

Do **not** generate Go for outputs. Declare the schema and hand it to the SDK:

```go
mcp.AddTool(server, &mcp.Tool{
    Name:         "get_order",
    OutputSchema: outputs["OrderOutputSchema"],
}, handler)
```

The SDK validates the result before it reaches the wire (`mcp/server.go`, "validating tool output").

**Describe the wire, not the Go type.** Three cases where they differ:

- **Money as string.** `Decimal` was `type Decimal = string` - a `"type": "number"` schema makes the server reject its own output.
- **The re-wrapped envelope.** `list_orders` returns `orders`, not the API envelope's `data`.
- **`omitempty` fields are optional.** Declaring omitted paging counters `required` rejects the server's own empty response.

Read the actual type and its JSON tags (`per_page` is `perPage`).

### Three things that will bite you

**1. The SDK resolves `OutputSchema` with no loader.** A `$ref` to another document panics at `AddTool` startup:

```go
panic: AddTool "list_orders": output schema: loading ./x.json:
  cannot resolve remote schemas: no loader passed to Schema.Resolve
```

Inline every `$ref` at generation time so the resolver only sees one self-contained document.

**2. `go-jsonschema` does not follow `$ref` at all.** A referenced property silently becomes `interface{}` with no error:

```go
Type interface{} `json:"type"`   // was {"type":"string","enum":["standard","rush"]}
```

Same fix: share one inliner so there is a single definition of "resolved".

**3. `go-jsonschema` does not descend into `allOf`.** Flatten single-element `allOf` override wrappers before generating, or the property degrades to `interface{}`.

Note what is **not** a trap: a `$ref` with a sibling `description` needs no wrapper in draft 2020-12 (`go-jsonschema` reads it directly and keeps the comment).

### Sharing

1. **One shared `$defs` file** - a single `shared/enums.json` every tool `$ref`s.
2. **One file per enum** - workaround when you cannot use `--only-models`.
3. **No shared schema files** - Go structs with `json` tags for smaller internal servers (spell out enum values in the tool `Description`).

For strategy 1:

```
schema/mcpserver/shared/enums.json
  $defs: order_type_input, order_type_output, currency, decimal, date

schema/mcpserver/order/create_arguments.json
  "type": { "$ref": "../shared/enums.json#/$defs/order_type_input" }
```

Commit both the sources (with refs) and the resolved copies. Resolve relative refs against the containing file's directory per RFC 3986, not the schema root. Every `$defs` entry needs a `description`.

On nullability: `anyOf: [{$ref}, {type: null}]` degrades to `interface{}`. Keep optional properties a plain `$ref` and let `null` live in the definition when genuinely nullable - then cover it with a test.

### Verify

Test both directions, and prove rejection tests are not vacuous:

```go
func TestOutputSchemaRejectsNumericAmount(t *testing.T) {
    // amount: "42.50" passes; amount: 42.5 must be refused
    // flipping the schema's amount to "number" makes this test fail
}
```

Also assert `additionalProperties: false`, every property has a description, and cross-file `$ref`s were inlined. Run a schema linter over the source tree before generation.

## MCP Apps panel (Go)

A tool linked to a panel that is an addition to a complete text result ([MCP_APPS.md](MCP_APPS.md)).

```go
const (
	extensionID = "io.modelcontextprotocol/ui"
	panelMIME   = "text/html;profile=mcp-app"
	panelURI    = "ui://gateway/report"
)

// The panel: HTML built to one file and embedded, served with the MCP Apps content type.
//
//go:embed panel/report.html
var reportHTML string

srv.AddResource(&mcp.Resource{URI: panelURI, Name: "report", MIMEType: panelMIME},
	func(_ context.Context, req *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
		return &mcp.ReadResourceResult{Contents: []*mcp.ResourceContents{
			{URI: req.Params.URI, MIMEType: panelMIME, Text: reportHTML},
		}}, nil
	})

// The tool: _meta.ui.resourceUri points at it, set unconditionally.
mcp.AddTool(srv, &mcp.Tool{
	Name: "get_report",
	Meta: mcp.Meta{"ui": map[string]any{"resourceUri": panelURI}},
}, getReport)

// A poll only the panel needs: hidden from the model.
mcp.AddTool(srv, &mcp.Tool{
	Name: "poll_report",
	Meta: mcp.Meta{"ui": map[string]any{"resourceUri": panelURI, "visibility": []string{"app"}}},
}, pollReport)
```

Detecting a host, for a log line or a decision that is not the result:

```go
func hostRendersPanels[P mcp.Params](req *mcp.ServerRequest[P]) bool {
	caps := req.ClientCapabilities() // per request on 2026-07-28; the session's initialize params before
	if caps == nil {
		return false
	}
	settings, _ := caps.Extensions[extensionID].(map[string]any)
	types, _ := settings["mimeTypes"].([]any)
	return slices.Contains(types, any(panelMIME))
}
```

Test with and without the capability over the in-memory pair:

```go
func connect(t *testing.T, srv *mcp.Server, caps *mcp.ClientCapabilities) *mcp.ClientSession {
	st, ct := mcp.NewInMemoryTransports()
	_, _ = srv.Connect(t.Context(), st, nil)
	cs, err := mcp.NewClient(&mcp.Implementation{Name: "c", Version: "0"},
		&mcp.ClientOptions{Capabilities: caps}).Connect(t.Context(), ct, nil)
	if err != nil {
		t.Fatal(err)
	}
	return cs
}

with := &mcp.ClientCapabilities{}
with.AddExtension(extensionID, map[string]any{"mimeTypes": []string{panelMIME}})

plain := callGetReport(t, connect(t, srv, &mcp.ClientCapabilities{}))
rich := callGetReport(t, connect(t, srv, with))
// assert: plain has non-empty text and structuredContent, and plain and rich carry the same content.
```

Also assert that no tool the model needs is `visibility: ["app"]`, that the panel resource reads with the MCP Apps MIME, and that its size stays under a budget.

## Tool surface audit skeletons (Go)

Catalog, groups, paths, output-schema trims, and byte-budget test. Methodology: [RECIPES.md §14](RECIPES.md#14-tool-surface-audit).

### Catalog, groups, paths

```go
type Group string

const (
	GroupCore     Group = "core"
	GroupPlanning Group = "planning"
)

// catalog is the single source of truth: tests compare it to what was registered,
// and docs quote it instead of a hand-written count.
var catalog = map[Group][]string{
	GroupCore:     {"list_entries", "get_entry", "create_entry"},
	GroupPlanning: {"list_plans", "create_plan"},
}

func Register(s *mcp.Server, deps Deps, groups ...Group) error {
	for _, g := range groups {
		for _, name := range catalog[g] {
			if err := registerOne(s, deps, name); err != nil {
				return fmt.Errorf("register %s: %w", name, err)
			}
		}
	}
	return nil
}

func build(deps Deps, enabled []Group) map[string]*mcp.Server {
	paths := map[Group]string{GroupCore: "/mcp", GroupPlanning: "/mcp/planning"}
	out := make(map[string]*mcp.Server, len(enabled))
	for _, g := range enabled {
		s := mcp.NewServer(&mcp.Implementation{Name: "svc-" + string(g), Version: "1"}, nil)
		if err := Register(s, deps, g); err != nil {
			panic(err) // startup only
		}
		out[paths[g]] = s
	}
	return out
}

func routes(servers map[string]*mcp.Server) http.Handler {
	mux := http.NewServeMux()
	for path, s := range servers {
		h := mcp.NewStreamableHTTPHandler(
			func(*http.Request) *mcp.Server { return s },
			&mcp.StreamableHTTPOptions{Stateless: true},
		)
		mux.Handle(path, h)
	}
	return mux
}
```

Invariant test: connect a client, call `tools/list`, compare to `catalog[group]` as a set, assert groups are pairwise disjoint and every tool has `readOnlyHint` or `destructiveHint` set.

### Output-schema trims and a byte budget (Go)

Measured on one server (7 tools): 179 KB with every referenced file inlined at each use, 57 KB after hoisting into `$defs` and stripping output prose, 25 KB after listing the one large shared type (a 7 KB entity in 6 output schemas) as `object`. Apply in that order and stop when the list is under budget.

```go
// bare drops the annotations of an output schema; every constraint stays.
// Keys under properties/$defs/patternProperties are names, not keywords.
func bare(node any) any {
	switch v := node.(type) {
	case map[string]any:
		for _, k := range []string{"description", "title", "examples", "$comment"} {
			delete(v, k)
		}
		for k, child := range v {
			if m, ok := child.(map[string]any); ok && slices.Contains(named, k) {
				for name, sub := range m {
					m[name] = bare(sub)
				}
				continue
			}
			v[k] = bare(child)
		}
	case []any:
		for i, child := range v {
			v[i] = bare(child)
		}
	}
	return node
}

var named = []string{"properties", "patternProperties", "$defs", "dependentSchemas"}

// opaque lists the large shared types as plain objects, then drops every $defs
// entry nothing references any more.
func opaque(doc map[string]any, keys ...string) map[string]any {
	defs, _ := doc["$defs"].(map[string]any)
	for _, k := range keys {
		if _, ok := defs[k]; ok {
			defs[k] = map[string]any{"type": "object"}
		}
	}
	pruneUnreferenced(doc, defs) // walk $ref from the root, delete the rest
	return doc
}

// checked holds every successful answer to the full contract: the SDK only
// sees the short schema. An answer that breaks it is logged and becomes an
// isError result; what the call already wrote stays written.
func checked[In, Out any](name string, full *jsonschema.Resolved, log *slog.Logger,
	h mcp.ToolHandlerFor[In, Out]) mcp.ToolHandlerFor[In, Out] {
	return func(ctx context.Context, req *mcp.CallToolRequest, in In) (*mcp.CallToolResult, Out, error) {
		res, out, err := h(ctx, req, in)
		if err != nil || (res != nil && res.IsError) {
			return res, out, err
		}
		raw, _ := json.Marshal(out)
		var v any
		_ = json.Unmarshal(raw, &v)
		if verr := full.Validate(v); verr != nil {
			log.Error("answer breaks its output contract", "tool", name, "err", verr)
			var zero Out
			return &mcp.CallToolResult{IsError: true, Content: []mcp.Content{
				&mcp.TextContent{Text: "internal error: the answer did not match its contract"}}}, zero, nil
		}
		return res, out, nil
	}
}
```

Resolve each tool's full contract once at startup (`jsonschema.Schema.Resolve`), not per request. Register with `OutputSchema: opaque(bare(doc), "entity")` and the handler wrapped in `checked`.

Budget test:

```go
const toolListBudget = 30_000 // bytes; a raise is a decision, note why here

func TestTheToolListStaysWithinItsBudget(t *testing.T) {
	session := connect(t) // in-process client, RECIPES_GO.md
	listed, err := session.ListTools(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	raw, _ := json.Marshal(listed.Tools)
	if len(raw) > toolListBudget {
		for _, tool := range listed.Tools {
			in, _ := json.Marshal(tool.InputSchema)
			out, _ := json.Marshal(tool.OutputSchema)
			t.Logf("%s: input %d, output %d bytes", tool.Name, len(in), len(out))
		}
		t.Fatalf("tool list %d bytes, budget %d", len(raw), toolListBudget)
	}
}
```

Keep a test that validates every answer the client receives against the full contract too, so a regression fails in CI before it is logged in production.
