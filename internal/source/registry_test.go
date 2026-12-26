package source

import (
	"archive/tar"
	"bytes"
	"compress/gzip"
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/fsperm"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

// buildTarball creates an in-memory .tar.gz from the given entries.
// Each entry is (name, content); a name ending with "/" is written as a directory.
func buildTarball(t *testing.T, entries []struct{ name, content string }) []byte {
	t.Helper()
	var buf bytes.Buffer
	gw := gzip.NewWriter(&buf)
	tw := tar.NewWriter(gw)

	for _, e := range entries {
		if e.name != "" && e.name[len(e.name)-1] == '/' {
			_ = tw.WriteHeader(&tar.Header{
				Typeflag: tar.TypeDir,
				Name:     e.name,
				Mode:     fsperm.Dir,
			})
			continue
		}
		body := []byte(e.content)
		_ = tw.WriteHeader(&tar.Header{
			Typeflag: tar.TypeReg,
			Name:     e.name,
			Size:     int64(len(body)),
			Mode:     fsperm.File,
		})
		_, _ = tw.Write(body)
	}
	_ = tw.Close()
	_ = gw.Close()
	return buf.Bytes()
}

func TestExtractTarball_normal(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()
	data := buildTarball(t, []struct{ name, content string }{
		{"go-architect/", ""},
		{"go-architect/SKILL.md", "version: 1.0.0\n"},
		{"go-architect/prompt.md", "hello\n"},
	})

	if err := extractTarball(bytes.NewReader(data), dest, "go-architect"); err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	if _, err := os.Stat(filepath.Join(dest, skill.SkillFileName)); err != nil {
		t.Errorf("SKILL.md not extracted: %v", err)
	}
	if _, err := os.Stat(filepath.Join(dest, "prompt.md")); err != nil {
		t.Errorf("prompt.md not extracted: %v", err)
	}
}

// TestEnsureCached_staleEmptyDir guards the install bug where an interrupted
// earlier download left an empty version dir that permanently shadowed the real
// archive: every later run saw the dir exist and skipped the download, so the
// installed junction pointed at empty content.
func TestEnsureCached_staleEmptyDir(t *testing.T) {
	t.Parallel()
	const name, version = "cli-tool-architect", "1.0.0"
	tarball := buildTarball(t, []struct{ name, content string }{
		{name + "/SKILL.md", "version: 1.0.0\n"},
	})

	var hits int
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		hits++
		_, _ = w.Write(tarball)
	}))
	defer srv.Close()

	cache := t.TempDir()
	r := newRegistry(Spec{}, cache)

	// Simulate the interrupted run: an empty version dir with no SKILL.md.
	skillDir := filepath.Join(cache, name, version)
	if err := os.MkdirAll(skillDir, fsperm.Dir); err != nil {
		t.Fatal(err)
	}

	got, err := r.ensureCached(context.Background(), name, version, srv.URL)
	if err != nil {
		t.Fatalf("ensureCached: %v", err)
	}
	if got != skillDir {
		t.Errorf("path = %q, want %q", got, skillDir)
	}
	if hits != 1 {
		t.Errorf("expected 1 download for stale empty cache, got %d", hits)
	}
	if !cacheComplete(skillDir) {
		t.Error("SKILL.md missing after re-fetch of stale cache")
	}

	// A second call now sees a complete cache and must not re-download.
	if _, err = r.ensureCached(context.Background(), name, version, srv.URL); err != nil {
		t.Fatalf("ensureCached (cached): %v", err)
	}
	if hits != 1 {
		t.Errorf("expected no re-download for complete cache, got %d hits", hits)
	}
}

func TestExtractTarball_zipSlip(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()

	var buf bytes.Buffer
	gw := gzip.NewWriter(&buf)
	tw := tar.NewWriter(gw)
	body := []byte("evil")
	_ = tw.WriteHeader(&tar.Header{
		Typeflag: tar.TypeReg,
		Name:     "skill/../../evil.txt",
		Size:     int64(len(body)),
		Mode:     fsperm.File,
	})
	_, _ = tw.Write(body)
	_ = tw.Close()
	_ = gw.Close()

	err := extractTarball(bytes.NewReader(buf.Bytes()), dest, skill.SkillsFolderName)
	if err == nil {
		t.Fatal("expected error for zip-slip path, got nil")
	}

	parent := filepath.Dir(dest)
	if _, statErr := os.Stat(filepath.Join(parent, "evil.txt")); statErr == nil {
		t.Error("zip-slip: evil.txt was written outside destination directory")
	}
}

func TestExtractTarball_rejectsSymlink(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()

	var buf bytes.Buffer
	gw := gzip.NewWriter(&buf)
	tw := tar.NewWriter(gw)
	_ = tw.WriteHeader(&tar.Header{
		Typeflag: tar.TypeSymlink,
		Name:     "skill/link",
		Linkname: "/etc/passwd",
	})
	_ = tw.Close()
	_ = gw.Close()

	if err := extractTarball(bytes.NewReader(buf.Bytes()), dest, skill.SkillsFolderName); err == nil {
		t.Fatal("expected error for symlink entry, got nil")
	}
}

func TestExtractTarball_stripPrefix(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()
	data := buildTarball(t, []struct{ name, content string }{
		{"myskill/SKILL.md", "version: 2.0.0\n"},
	})

	if err := extractTarball(bytes.NewReader(data), dest, "myskill"); err != nil {
		t.Fatalf("unexpected error: %v", err)
	}

	content, err := os.ReadFile(filepath.Join(dest, skill.SkillFileName))
	if err != nil {
		t.Fatalf("SKILL.md not found: %v", err)
	}
	if string(content) != "version: 2.0.0\n" {
		t.Errorf("unexpected content: %q", string(content))
	}
}

func TestRegistryAllCarriesDescription(t *testing.T) {
	t.Parallel()

	body := `{"skills":{"go-architect":{"name":"go-architect","description":"Go standards","latest":"1.2.0","versions":{"1.2.0":{"version":"1.2.0","archive_url":"http://example/g.tar.gz"}}}}}`
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, _ *http.Request) {
		_, _ = w.Write([]byte(body))
	}))
	defer srv.Close()

	r := newRegistry(Spec{URL: srv.URL}, t.TempDir())
	skills, err := r.All(context.Background())
	if err != nil {
		t.Fatalf("All: %v", err)
	}
	if len(skills) != 1 {
		t.Fatalf("got %d skills, want 1", len(skills))
	}
	if skills[0].Description != "Go standards" || skills[0].Version != "1.2.0" {
		t.Errorf("All = %+v, want description and latest", skills[0])
	}
}

func TestRegistryResolvesRetiredName(t *testing.T) {
	t.Parallel()

	data := buildTarball(t, []struct{ name, content string }{
		{"hexagonal-architecture/", ""},
		{"hexagonal-architecture/SKILL.md", "name: hexagonal-architecture\nversion: 2.0.0\n"},
	})

	var indexBody string
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/"+IndexFileName {
			_, _ = w.Write([]byte(indexBody))
			return
		}
		_, _ = w.Write(data)
	}))
	defer srv.Close()

	indexBody = `{"version":2,"aliases":{"hexagonal-arch":"hexagonal-architecture"},` +
		`"skills":{"hexagonal-arch":{"name":"hexagonal-arch","deprecated":true,"latest":"1.2.1",` +
		`"versions":{"1.2.1":{"version":"1.2.1","archive_url":"` + srv.URL + `/old.tar.gz"}}},` +
		`"hexagonal-architecture":{"name":"hexagonal-architecture","latest":"2.0.0",` +
		`"versions":{"2.0.0":{"version":"2.0.0","archive_url":"` + srv.URL + `/new.tar.gz"}}}}}`

	r := newRegistry(Spec{URL: srv.URL}, t.TempDir())
	s, err := r.Find(context.Background(), "hexagonal-arch")
	if err != nil {
		t.Fatalf("Find: %v", err)
	}
	if s.Name != "hexagonal-architecture" {
		t.Errorf("Name = %q, want the canonical name", s.Name)
	}
	if s.Version != "2.0.0" {
		t.Errorf("Version = %q, want the new latest", s.Version)
	}
}

func TestResolveAlias(t *testing.T) {
	t.Parallel()

	aliases := map[string]string{"old-name": "new-name"}
	if got := ResolveAlias("old-name", aliases); got != "new-name" {
		t.Errorf("ResolveAlias(old) = %q, want new-name", got)
	}
	if got := ResolveAlias("other", aliases); got != "other" {
		t.Errorf("ResolveAlias(other) = %q, want other", got)
	}
}

func TestExtractTarballWithLimits_oversizedFile(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()
	data := buildTarball(t, []struct{ name, content string }{
		{"myskill/SKILL.md", "0123456789"},
	})

	lim := tarLimits{maxTotalBytes: 100, maxFileBytes: 5, maxFiles: 10}
	if err := extractTarballWithLimits(bytes.NewReader(data), dest, "myskill", lim); err == nil {
		t.Fatal("expected error for oversized tar entry, got nil")
	}
}

func TestExtractTarballWithLimits_oversizedTotal(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()
	data := buildTarball(t, []struct{ name, content string }{
		{"myskill/a.txt", "123456"},
		{"myskill/b.txt", "789012"},
	})

	lim := tarLimits{maxTotalBytes: 10, maxFileBytes: 10, maxFiles: 10}
	if err := extractTarballWithLimits(bytes.NewReader(data), dest, "myskill", lim); err == nil {
		t.Fatal("expected error for oversized total extracted bytes, got nil")
	}
}

func TestExtractTarballWithLimits_tooManyFiles(t *testing.T) {
	t.Parallel()
	dest := t.TempDir()
	data := buildTarball(t, []struct{ name, content string }{
		{"myskill/a.txt", "a"},
		{"myskill/b.txt", "b"},
	})

	lim := tarLimits{maxTotalBytes: 100, maxFileBytes: 10, maxFiles: 1}
	if err := extractTarballWithLimits(bytes.NewReader(data), dest, "myskill", lim); err == nil {
		t.Fatal("expected error for exceeding max file count, got nil")
	}
}
