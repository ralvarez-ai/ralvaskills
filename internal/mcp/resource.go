package mcp

import (
	"context"
	"encoding/json"
	"fmt"

	sdk "github.com/modelcontextprotocol/go-sdk/mcp"

	"go.ralva.dev/ralvaskills/v3/internal/sourceops"
)

const (
	catalogURI          = "rsk://catalog"
	sourcesURI          = "rsk://sources"
	catalogMIME         = "application/json"
	descriptionLimit    = 200
	descriptionEllipsis = "…"
)

// catalogEntry is one skill in the rsk://catalog resource payload. The full
// version list is omitted: search and profile need only the latest.
type catalogEntry struct {
	Name        string `json:"name"`
	Description string `json:"description"`
	Latest      string `json:"latest"`
	Personal    bool   `json:"personal"`
}

func registerCatalogResource(srv *sdk.Server, deps Deps) {
	srv.AddResource(&sdk.Resource{
		URI:   catalogURI,
		Name:  "rsk-catalog",
		Title: "ralvaskills catalog",
		Description: "Catalog of the skills available in ralvaskills. Descriptions are " +
			"truncated; use search_skills to filter by project.",
		MIMEType: catalogMIME,
	}, catalogHandler(deps))
}

func catalogHandler(deps Deps) sdk.ResourceHandler {
	return func(ctx context.Context, _ *sdk.ReadResourceRequest) (*sdk.ReadResourceResult, error) {
		entries, err := deps.catalog(ctx)
		if err != nil {
			return nil, fmt.Errorf("read catalog: %w", err)
		}

		payload := make([]catalogEntry, 0, len(entries))
		for _, e := range entries {
			payload = append(payload, catalogEntry{
				Name:        e.Name,
				Description: truncate(e.Description, descriptionLimit),
				Latest:      e.Latest,
				Personal:    e.Personal,
			})
		}
		data, err := json.Marshal(payload)
		if err != nil {
			return nil, fmt.Errorf("marshal catalog: %w", err)
		}

		return &sdk.ReadResourceResult{Contents: []*sdk.ResourceContents{{
			URI:      catalogURI,
			MIMEType: catalogMIME,
			Text:     string(data),
		}}}, nil
	}
}

// registerSourcesResource exposes the same source inventory as list_sources as
// a resource, so a client that supports resources can read it without a tool
// call. Private sources stay hidden, as everywhere in the server.
func registerSourcesResource(srv *sdk.Server, deps Deps) {
	srv.AddResource(&sdk.Resource{
		URI:   sourcesURI,
		Name:  "rsk-sources",
		Title: "rsk sources",
		Description: "Skill sources on this machine (built-in and declared) and whether each is " +
			"trusted. Private sources are hidden.",
		MIMEType: catalogMIME,
	}, func(_ context.Context, _ *sdk.ReadResourceRequest) (*sdk.ReadResourceResult, error) {
		views, err := sourceops.List(deps.sourceEnv())
		if err != nil {
			return nil, fmt.Errorf("list sources: %w", err)
		}
		data, err := json.Marshal(ListSourcesOut{Sources: views})
		if err != nil {
			return nil, fmt.Errorf("marshal sources: %w", err)
		}

		return &sdk.ReadResourceResult{Contents: []*sdk.ResourceContents{{
			URI:      sourcesURI,
			MIMEType: catalogMIME,
			Text:     string(data),
		}}}, nil
	})
}

// truncate caps s at limit runes, appending an ellipsis when it cuts. It counts
// runes, not bytes, so it never splits a multi-byte character.
func truncate(s string, limit int) string {
	runes := []rune(s)
	if len(runes) <= limit {
		return s
	}
	return string(runes[:limit]) + descriptionEllipsis
}
