package project

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/tool"
)

func TestRegisterMCPRollsBackEarlierClientsOnFailure(t *testing.T) {
	bin := t.TempDir()
	rsk := filepath.Join(bin, "rsk")
	if err := os.WriteFile(rsk, []byte("#!/bin/sh\n"), 0o755); err != nil {
		t.Fatal(err)
	}
	t.Setenv("PATH", bin)

	cwd := t.TempDir()
	mcpPath := filepath.Join(cwd, tool.MCPFileName)
	original := `{"mcpServers":{"other":{"command":"other"}}}` + "\n"
	if err := os.WriteFile(mcpPath, []byte(original), 0o600); err != nil {
		t.Fatal(err)
	}
	claudePath := filepath.Join(cwd, tool.ClaudeFileName)
	originalClaude := "hand-written line\n"
	if err := os.WriteFile(claudePath, []byte(originalClaude), 0o644); err != nil {
		t.Fatal(err)
	}
	// A regular file where Codex's config directory belongs makes its
	// registration fail after Claude's write already succeeded.
	codexBlocker := filepath.Join(cwd, ".codex")
	if err := os.WriteFile(codexBlocker, []byte("not a dir\n"), 0o644); err != nil {
		t.Fatal(err)
	}

	if _, err := RegisterMCP(cwd, []tool.ID{tool.ClaudeID, tool.CodexID}); err == nil {
		t.Fatal("want an error from the failing Codex registration")
	}

	got, err := os.ReadFile(mcpPath)
	if err != nil {
		t.Fatal(err)
	}
	if string(got) != original {
		t.Fatalf("Claude config was not restored:\n%s", got)
	}
	info, err := os.Stat(mcpPath)
	if err != nil {
		t.Fatal(err)
	}
	if info.Mode().Perm() != 0o600 {
		t.Fatalf("Claude config mode = %o, want 600", info.Mode().Perm())
	}
	if got, err = os.ReadFile(claudePath); err != nil || string(got) != originalClaude {
		t.Fatalf("CLAUDE.md was not restored: %q, %v", got, err)
	}
	if got, err = os.ReadFile(codexBlocker); err != nil || !strings.Contains(string(got), "not a dir") {
		t.Fatalf(".codex blocker was modified: %q, %v", got, err)
	}
}

func TestRegisterMCPRemovesCreatedConfigOnRollback(t *testing.T) {
	bin := t.TempDir()
	if err := os.WriteFile(filepath.Join(bin, "rsk"), []byte("#!/bin/sh\n"), 0o755); err != nil {
		t.Fatal(err)
	}
	t.Setenv("PATH", bin)

	cwd := t.TempDir()
	if err := os.WriteFile(filepath.Join(cwd, ".codex"), []byte("not a dir\n"), 0o644); err != nil {
		t.Fatal(err)
	}

	if _, err := RegisterMCP(cwd, []tool.ID{tool.ClaudeID, tool.CodexID}); err == nil {
		t.Fatal("want an error from the failing Codex registration")
	}

	if _, err := os.Stat(filepath.Join(cwd, tool.MCPFileName)); !os.IsNotExist(err) {
		t.Fatalf(".mcp.json should have been removed on rollback, stat err = %v", err)
	}
	if _, err := os.Stat(filepath.Join(cwd, tool.ClaudeFileName)); !os.IsNotExist(err) {
		t.Fatalf("CLAUDE.md should have been removed on rollback, stat err = %v", err)
	}
}
