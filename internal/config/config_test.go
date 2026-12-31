package config

import (
	"os"
	"path/filepath"
	"strings"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

func TestLoadCatalogMalformedUserFile(t *testing.T) {
	t.Parallel()
	path := filepath.Join(t.TempDir(), "catalog.toml")
	if err := os.WriteFile(path, []byte("this is not toml {{{"), 0o600); err != nil {
		t.Fatal(err)
	}
	got, err := LoadCatalog(path)
	if err == nil {
		t.Fatal("expected error for malformed user catalog, got nil")
	}
	if len(got) == 0 {
		t.Error("malformed user catalog should still return the embedded defaults")
	}
}

func TestLoadCatalogAcceptsDeclaredSourceRef(t *testing.T) {
	t.Parallel()
	path := filepath.Join(t.TempDir(), "catalog.toml")
	body := `
[[bundle]]
name = "android-ext"
description = "Android with upstream skills"
skills = [
  { name = "android-architect", source = "local" },
  { name = "r8-analyzer", source = "@android/skills" },
  { name = "go-architect", source = "@ralvarezdev/ralvaskills" },
]
`
	if err := os.WriteFile(path, []byte(body), 0o600); err != nil {
		t.Fatal(err)
	}
	got, err := LoadCatalog(path)
	if err != nil {
		t.Fatalf("LoadCatalog: %v", err)
	}
	b, ok := FindBundle(got, "android-ext")
	if !ok {
		t.Fatal("android-ext bundle missing")
	}
	if b.Skills[1].Source != skill.DeclaredSource("@android/skills") {
		t.Errorf("external source = %q, want @android/skills", b.Skills[1].Source)
	}
	if b.Skills[2].Source != skill.SourceRegistry {
		t.Errorf("alias source = %q, want registry", b.Skills[2].Source)
	}
}

func TestLoadCatalogRejectsMalformedSourceRef(t *testing.T) {
	t.Parallel()
	path := filepath.Join(t.TempDir(), "catalog.toml")
	body := `
[[bundle]]
name = "bad"
skills = [{ name = "x", source = "not-a-source" }]
`
	if err := os.WriteFile(path, []byte(body), 0o600); err != nil {
		t.Fatal(err)
	}
	_, err := LoadCatalog(path)
	if err == nil || !strings.Contains(err.Error(), "not-a-source") {
		t.Fatalf("expected invalid source error, got %v", err)
	}
}

func TestLoadCatalogMissingUserFileReturnsDefaults(t *testing.T) {
	t.Parallel()
	got, err := LoadCatalog(filepath.Join(t.TempDir(), "absent.toml"))
	if err != nil {
		t.Fatalf("LoadCatalog: %v", err)
	}
	if len(got) == 0 {
		t.Fatal("expected the embedded default bundles")
	}
}

func TestEffectiveRegistryURL(t *testing.T) {
	cfg := Config{RegistryURL: "https://file.example"}
	t.Setenv(EnvRegistryURL, "")
	if got := cfg.EffectiveRegistryURL(); got != "https://file.example" {
		t.Fatalf("file value: got %q", got)
	}
	t.Setenv(EnvRegistryURL, " https://env.example/registry/ ")
	if got := cfg.EffectiveRegistryURL(); got != "https://env.example/registry" {
		t.Fatalf("env override: got %q", got)
	}
	if cfg.RegistryURL != "https://file.example" {
		t.Fatalf("the stored value must not change: %q", cfg.RegistryURL)
	}
}
