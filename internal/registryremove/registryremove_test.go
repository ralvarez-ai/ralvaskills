package registryremove

import (
	"os"
	"path/filepath"
	"slices"
	"testing"
)

const testIndex = `{
  "version": 2,
  "generated_at": "2026-01-01T00:00:00Z",
  "skills": {
    "demo": {
      "name": "demo",
      "latest": "1.2.0",
      "versions": {
        "1.0.0": {"version": "1.0.0"},
        "1.1.0": {"version": "1.1.0"},
        "1.2.0": {"version": "1.2.0"}
      }
    }
  }
}`

func demoEntry() *skillEntry {
	return &skillEntry{Versions: map[string]*versionEntry{"1.0.0": {}, "1.1.0": {}, "1.2.0": {}}}
}

func TestSelectVersions(t *testing.T) {
	t.Parallel()

	tests := []struct {
		name         string
		version      string
		minV, maxV   string
		want         []string
		wantErr      bool
		wantWholeSet bool
	}{
		{name: "exact", version: "1.1.0", want: []string{"1.1.0"}},
		{name: "missing exact", version: "9.9.9", wantErr: true},
		{name: "range", minV: "1.1.0", maxV: "1.2.0", want: []string{"1.1.0", "1.2.0"}},
		{name: "open lower bound", maxV: "1.0.0", want: []string{"1.0.0"}},
		{name: "whole skill", want: []string{"1.0.0", "1.1.0", "1.2.0"}},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			t.Parallel()

			got, err := selectVersions(demoEntry(), tt.version, tt.minV, tt.maxV)
			if (err != nil) != tt.wantErr {
				t.Fatalf("err = %v, wantErr %v", err, tt.wantErr)
			}
			slices.Sort(got)
			if !tt.wantErr && !slices.Equal(got, tt.want) {
				t.Errorf("selectVersions = %v, want %v", got, tt.want)
			}
		})
	}
}

func TestRunValidatesBeforeTouchingAnything(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "index.json")
	if err := os.WriteFile(path, []byte(testIndex), 0o600); err != nil {
		t.Fatal(err)
	}

	bad := []Options{
		{IndexPath: path},
		{IndexPath: path, Skill: "demo", Version: "1.0.0", Min: "1.0.0"},
		{IndexPath: path, Skill: "demo", Version: "1.0"},
		{IndexPath: path, Skill: "ghost"},
	}
	for _, o := range bad {
		if err := Run(o); err == nil {
			t.Errorf("Run(%+v) = nil, want an error", o)
		}
	}
}

func TestRunDryRunLeavesTheIndexUntouched(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "index.json")
	if err := os.WriteFile(path, []byte(testIndex), 0o600); err != nil {
		t.Fatal(err)
	}

	if err := Run(Options{IndexPath: path, Skill: "demo", Version: "1.1.0", DryRun: true}); err != nil {
		t.Fatalf("dry run: %v", err)
	}
	got, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	if string(got) != testIndex {
		t.Errorf("dry run changed the index:\n%s", got)
	}
}

func TestRunSkipGitHubRemovesTheVersionFromTheIndex(t *testing.T) {
	t.Parallel()

	path := filepath.Join(t.TempDir(), "index.json")
	if err := os.WriteFile(path, []byte(testIndex), 0o600); err != nil {
		t.Fatal(err)
	}

	if err := Run(Options{IndexPath: path, Skill: "demo", Version: "1.1.0", SkipGitHub: true}); err != nil {
		t.Fatalf("run: %v", err)
	}
	idx, err := loadIndex(path)
	if err != nil {
		t.Fatal(err)
	}
	if _, ok := idx.Skills["demo"].Versions["1.1.0"]; ok {
		t.Error("1.1.0 is still in the index")
	}
	if len(idx.Skills["demo"].Versions) != 2 {
		t.Errorf("versions = %d, want 2", len(idx.Skills["demo"].Versions))
	}
}

func TestGitHubRepoDefault(t *testing.T) {
	t.Parallel()

	if GitHubRepoDefault != "ralvarez-ai/ralvaskills" {
		t.Errorf("GitHubRepoDefault = %q, want ralvarez-ai/ralvaskills", GitHubRepoDefault)
	}
}

func TestIsNotFound(t *testing.T) {
	t.Parallel()

	tests := []struct {
		output string
		want   bool
	}{
		{"release not found", true},
		{"HTTP 404: Not Found", true},
		{"no releases found", true},
		{"HTTP 500: server error", false},
		{"network is unreachable", false},
		{"", false},
	}
	for _, tt := range tests {
		if got := isNotFound(tt.output); got != tt.want {
			t.Errorf("isNotFound(%q) = %v, want %v", tt.output, got, tt.want)
		}
	}
}

//nolint:paralleltest // t.Setenv rewrites PATH for the process
func TestDeleteGitHubTagsMissingReleaseIsSuccess(t *testing.T) {
	fakeGH(t, `#!/bin/sh
case "$1" in
  release) echo "release not found" >&2; exit 1 ;;
esac
exit 0
`)

	if err := deleteGitHubTags([]string{"demo@v1.0.0"}, GitHubRepoDefault); err != nil {
		t.Fatalf("deleteGitHubTags: %v", err)
	}
}

//nolint:paralleltest // t.Setenv rewrites PATH for the process
func TestDeleteGitHubTagsOtherErrorFails(t *testing.T) {
	fakeGH(t, `#!/bin/sh
echo "HTTP 500: server error" >&2
exit 1
`)

	err := deleteGitHubTags([]string{"demo@v1.0.0"}, GitHubRepoDefault)
	if err == nil {
		t.Fatal("deleteGitHubTags returned nil, want an error")
	}
}

func fakeGH(t *testing.T, script string) {
	t.Helper()
	dir := t.TempDir()
	path := filepath.Join(dir, "gh")
	if err := os.WriteFile(path, []byte(script), 0o755); err != nil {
		t.Fatal(err)
	}
	t.Setenv("PATH", dir+":"+os.Getenv("PATH"))
}
