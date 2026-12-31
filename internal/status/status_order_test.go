package status_test

import (
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/config"
	"go.ralva.dev/ralvaskills/v3/internal/status"
)

func TestBuildSectionsOrdersGlobalTargetsDeterministically(t *testing.T) {
	t.Parallel()
	cfg := config.Config{
		GlobalTargets: map[string]string{
			"opencode":    "/tmp/opencode",
			"antigravity": "/tmp/antigravity",
			"claude-code": "/tmp/claude-code",
		},
	}
	want := []string{"Global — antigravity", "Global — claude-code", "Global — opencode"}
	for range 20 {
		sections := status.BuildSections(cfg, true, false, "", nil)
		if len(sections) != len(want) {
			t.Fatalf("len(sections) = %d, want %d", len(sections), len(want))
		}
		for i, title := range want {
			if sections[i].Title != title {
				t.Fatalf("sections[%d].Title = %q, want %q", i, sections[i].Title, title)
			}
		}
	}
}
