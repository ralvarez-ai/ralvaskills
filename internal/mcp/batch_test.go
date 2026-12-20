package mcp_test

import (
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/mcp"
	"go.ralva.dev/ralvaskills/v3/internal/sourceops"
)

func TestSourceBatchItems(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)

	var added mcp.BatchResult[sourceops.Change]
	res := w.call(t, "add_source", map[string]any{
		"items": []any{
			map[string]any{"target": "@acme/one"},
			map[string]any{"target": "@acme/two"},
		},
	}, &added)
	if res.IsError || added.Succeeded != 2 || added.Failed != 0 || len(added.Results) != 2 {
		t.Fatalf("add_source batch = %+v (error %v)", added, errorText(res))
	}
	if added.Results[0].Index != 0 || added.Results[1].Index != 1 ||
		!added.Results[0].OK || added.Results[0].Value == nil ||
		added.Results[0].Value.Source.ID != "@acme/one" {
		t.Errorf("add_source results = %+v", added.Results)
	}

	var removed mcp.BatchResult[sourceops.Change]
	res = w.call(t, "remove_source", map[string]any{
		"dry_run": true,
		"items": []any{
			map[string]any{"id": "@acme/one"},
			map[string]any{"id": "@acme/missing"},
		},
	}, &removed)
	if res.IsError || removed.Succeeded != 1 || removed.Failed != 1 || len(removed.Results) != 2 {
		t.Fatalf("remove_source batch = %+v (error %v)", removed, errorText(res))
	}
	if !removed.Results[0].OK || !removed.Results[0].Value.DryRun ||
		removed.Results[1].OK || removed.Results[1].Error == "" {
		t.Errorf("remove_source results = %+v", removed.Results)
	}

	for _, mixed := range []struct {
		name string
		args map[string]any
	}{
		{"remove_source", map[string]any{
			"id": "@acme/two", "items": []any{map[string]any{"id": "@acme/one"}},
		}},
		{"test_source", map[string]any{"items": []any{}}},
	} {
		if mixedRes := w.call(t, mixed.name, mixed.args, nil); !mixedRes.IsError {
			t.Errorf("%s accepted a mixed or empty form", mixed.name)
		}
	}
}
