package mcp_test

import (
	"path/filepath"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/mcp"
)

func TestProjectProfileSuggestsExternalSourcesForAndroid(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	fixture := filepath.Join("testdata", "fixtures", "android")

	var before mcp.ProjectProfileOut
	if res := w.call(t, "project_profile", map[string]any{"path": fixture}, &before); res.IsError {
		t.Fatal(errorText(res))
	}
	if len(before.SuggestedSources) != 2 ||
		before.SuggestedSources[0].ID != "@android/skills" ||
		before.SuggestedSources[1].ID != "@kotlin/kotlin-agent-skills" {
		t.Fatalf("suggested_sources before = %+v", before.SuggestedSources)
	}

	w.call(t, "add_source", map[string]any{"target": "@android/skills", "roots": []string{"skills"}}, nil)
	var after mcp.ProjectProfileOut
	if res := w.call(t, "project_profile", map[string]any{"path": fixture}, &after); res.IsError {
		t.Fatal(errorText(res))
	}
	if len(after.SuggestedSources) != 1 || after.SuggestedSources[0].ID != "@kotlin/kotlin-agent-skills" {
		t.Fatalf("suggested_sources after = %+v, want only kotlin", after.SuggestedSources)
	}
}
