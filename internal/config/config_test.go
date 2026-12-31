package config

import (
	"os"
	"path/filepath"
	"testing"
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
