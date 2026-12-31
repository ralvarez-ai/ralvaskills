package config

import (
	_ "embed"
	"fmt"
	"os"

	"github.com/pelletier/go-toml/v2"

	"go.ralva.dev/ralvaskills/v3/internal/cmdx"
	"go.ralva.dev/ralvaskills/v3/internal/schema"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

//go:embed catalog.toml
var defaultCatalogData []byte

type (
	// SkillRef is a reference to a named skill from a specific source.
	SkillRef struct {
		Name   string       `toml:"name"`
		Source skill.Source `toml:"source"`
	}

	// Bundle is a named, ordered set of skill references.
	Bundle struct {
		Name        string     `toml:"name"`
		Description string     `toml:"description"`
		Skills      []SkillRef `toml:"skills"`
	}

	// rawSkillRef decodes a TOML bundle member before converting its source
	// string with skill.SourceFromIdentity, so bundles may reference declared
	// git sources (@owner/repo) without relaxing skill.Source.UnmarshalText.
	rawSkillRef struct {
		Name   string `toml:"name"`
		Source string `toml:"source"`
	}

	rawBundle struct {
		Name        string        `toml:"name"`
		Description string        `toml:"description"`
		Skills      []rawSkillRef `toml:"skills"`
	}

	// catalogFile is the top-level shape of a catalog TOML file.
	catalogFile struct {
		// SchemaVersion identifies the file format version. Version 0 is
		// accepted as legacy (pre-versioning) and treated as version 1.
		SchemaVersion schema.Version `toml:"version,omitempty"`
		Bundle        []rawBundle    `toml:"bundle"`
	}
)

// LoadCatalog returns the merged bundle catalog. It always starts with the
// embedded defaults and then applies user overrides from userCatalogPath.
// Pass an empty string to use DefaultCatalogPath.
//
// When the user catalog exists but cannot be read or parsed, the embedded
// defaults are returned together with a non-nil error. Callers should surface
// this error as a warning — rsk continues to work, but user customisations are
// not applied.
func LoadCatalog(userCatalogPath string) ([]Bundle, error) {
	defaults := mustParseEmbedded()

	if userCatalogPath == "" {
		userCatalogPath = DefaultCatalogPath()
	}

	raw, err := os.ReadFile(userCatalogPath)
	if os.IsNotExist(err) {
		return defaults, nil
	}
	if err != nil {
		return defaults, fmt.Errorf("user catalog unreadable (%s): %w", userCatalogPath, err)
	}

	var user catalogFile
	if err = toml.Unmarshal(raw, &user); err != nil {
		return defaults, fmt.Errorf("user catalog parse error (%s): %w", userCatalogPath, err)
	}
	if err = schema.Check(user.SchemaVersion, schema.Catalog); err != nil {
		return defaults, fmt.Errorf("user catalog %s: %w", userCatalogPath, err)
	}
	decoded, err := decodeBundles(user.Bundle)
	if err != nil {
		return defaults, fmt.Errorf("user catalog parse error (%s): %w", userCatalogPath, err)
	}

	return merge(defaults, decoded), nil
}

// mustParseEmbedded parses the embedded catalog.toml and panics on failure.
// A parse error here is a build-time bug, not a runtime condition.
func mustParseEmbedded() []Bundle {
	var cat catalogFile
	if err := toml.Unmarshal(defaultCatalogData, &cat); err != nil {
		cmdx.Must(err, "bundles: embedded catalog.toml is malformed")
	}
	bundles, err := decodeBundles(cat.Bundle)
	if err != nil {
		cmdx.Must(err, "bundles: embedded catalog.toml has an invalid source")
	}
	return bundles
}

func decodeBundles(raw []rawBundle) ([]Bundle, error) {
	out := make([]Bundle, 0, len(raw))
	for _, b := range raw {
		refs := make([]SkillRef, 0, len(b.Skills))
		for _, r := range b.Skills {
			src, err := skill.SourceFromIdentity(r.Source)
			if err != nil {
				return nil, fmt.Errorf("bundle %q skill %q: %w", b.Name, r.Name, err)
			}
			refs = append(refs, SkillRef{Name: r.Name, Source: src})
		}
		out = append(out, Bundle{Name: b.Name, Description: b.Description, Skills: refs})
	}
	return out, nil
}

// merge applies user bundles on top of defaults. A user bundle whose name
// matches an existing default replaces it entirely; bundles with new names
// are appended in the order they appear in the user catalog.
func merge(defaults, user []Bundle) []Bundle {
	index := make(map[string]int, len(defaults))
	result := make([]Bundle, 0, len(defaults)+len(user))
	result = append(result, defaults...)
	for i, b := range result {
		index[b.Name] = i
	}
	for _, b := range user {
		if i, ok := index[b.Name]; ok {
			result[i] = b
		} else {
			result = append(result, b)
		}
	}
	return result
}

// FindBundle returns the bundle with the given name, and whether it was found.
func FindBundle(bundles []Bundle, name string) (Bundle, bool) {
	for _, b := range bundles {
		if b.Name == name {
			return b, true
		}
	}
	return Bundle{}, false
}
