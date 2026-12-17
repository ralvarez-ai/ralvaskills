package tool_test

import (
	"os"
	"path/filepath"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/tool"
)

func TestOpenCodeMCPRefusesModifiedRemovalAndConflictingLegacy(t *testing.T) {
	t.Parallel()

	t.Run("modified v2 entry", func(t *testing.T) {
		t.Parallel()
		dir := t.TempDir()
		path := filepath.Join(dir, tool.OpenCodeFileName)
		writeFile(t, path, `{"mcp":{"servers":{"rsk":`+
			`{"type":"local","command":["rsk","mcp","--read-only","--extra"]}}}}`)
		if err := mustTool(t, tool.OpenCodeID).UnregisterMCP(dir); err == nil {
			t.Fatal("expected refusal to remove a modified rsk entry")
		}
	})

	t.Run("modified v1 entry", func(t *testing.T) {
		t.Parallel()
		dir := t.TempDir()
		path := filepath.Join(dir, tool.OpenCodeFileName)
		writeFile(t, path, `{"mcp":{"rsk":{"type":"local","command":["other"],"enabled":true}}}`)
		if err := mustTool(t, tool.OpenCodeID).UnregisterMCP(dir); err == nil {
			t.Fatal("expected refusal to remove a modified rsk entry")
		}
	})

	t.Run("legacy and v2 conflict", func(t *testing.T) {
		t.Parallel()
		dir := t.TempDir()
		path := filepath.Join(dir, tool.OpenCodeFileName)
		original := `{"mcp":{"rsk":{"type":"local","command":["rsk","mcp"],"enabled":true},` +
			`"servers":{"other":{"type":"local","command":["other"]}}}}`
		writeFile(t, path, original)
		client := mustTool(t, tool.OpenCodeID)
		if _, err := client.RegisterMCP(dir); err == nil {
			t.Fatal("expected conflict between mcp.rsk and mcp.servers")
		}
		if err := client.UnregisterMCP(dir); err == nil {
			t.Fatal("expected conflict on unregister too")
		}
		if got := readFile(t, path); got != original {
			t.Fatalf("config changed: %s", got)
		}
	})
}

func TestOpenCodeMCPRefusesSymlinkedConfig(t *testing.T) {
	t.Parallel()
	dir := t.TempDir()
	target := filepath.Join(t.TempDir(), "target.json")
	writeFile(t, target, `{"mcp":{}}`)
	link := filepath.Join(dir, tool.OpenCodeFileName)
	if err := os.Symlink(target, link); err != nil {
		t.Skipf("symlink: %v", err)
	}
	client := mustTool(t, tool.OpenCodeID)
	if _, err := client.RegisterMCP(dir); err == nil {
		t.Fatal("expected RegisterMCP to refuse a symlinked config")
	}
	if err := client.UnregisterMCP(dir); err == nil {
		t.Fatal("expected UnregisterMCP to refuse a symlinked config")
	}
	if got := readFile(t, target); got != `{"mcp":{}}` {
		t.Fatalf("symlink target was modified: %s", got)
	}
}
