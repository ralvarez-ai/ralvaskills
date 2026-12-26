package registrygen

import (
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

func writeFixture(t *testing.T, version string) Options {
	t.Helper()

	root := t.TempDir()
	skillDir := filepath.Join(root, "skills", "demo", "demo-skill")
	if err := os.MkdirAll(skillDir, 0o755); err != nil {
		t.Fatal(err)
	}
	md := "---\nname: demo-skill\nversion: " + version + "\ndescription: A demo skill.\n---\n\n# Demo\n"
	if err := os.WriteFile(filepath.Join(skillDir, "SKILL.md"), []byte(md), 0o600); err != nil {
		t.Fatal(err)
	}
	aliases := filepath.Join(root, "aliases.toml")
	if err := os.WriteFile(aliases, []byte("[aliases]\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	return Options{
		SkillsDir:  filepath.Join(root, "skills"),
		OutputDir:  filepath.Join(root, "dist"),
		GitHubRepo: GitHubRepoDefault,
		Aliases:    aliases,
	}
}

func TestRunWritesTheTarballAndTheIndex(t *testing.T) {
	t.Parallel()

	o := writeFixture(t, "1.0.0")
	if err := Run(o); err != nil {
		t.Fatalf("Run: %v", err)
	}
	for _, name := range []string{"demo-skill-v1.0.0.tar.gz", indexFileName, newVersionsFileName} {
		if _, err := os.Stat(filepath.Join(o.OutputDir, name)); err != nil {
			t.Errorf("missing %s: %v", name, err)
		}
	}
}

func TestRunSkipsAVersionThatIsAlreadyInTheIndex(t *testing.T) {
	t.Parallel()

	o := writeFixture(t, "1.0.0")
	if err := Run(o); err != nil {
		t.Fatalf("first run: %v", err)
	}

	o.ExistingIndex = filepath.Join(o.OutputDir, indexFileName)
	o.OutputDir = filepath.Join(filepath.Dir(o.OutputDir), "dist2")
	if err := Run(o); err != nil {
		t.Fatalf("second run: %v", err)
	}
	if _, err := os.Stat(filepath.Join(o.OutputDir, "demo-skill-v1.0.0.tar.gz")); !os.IsNotExist(err) {
		t.Errorf("a published version was packed again (stat err = %v)", err)
	}
}

func TestCheckWritesNothingAndRejectsABadVersion(t *testing.T) {
	t.Parallel()

	o := writeFixture(t, "1.0.0")
	o.Check = true
	if err := Run(o); err != nil {
		t.Fatalf("check on a valid version: %v", err)
	}
	if _, err := os.Stat(o.OutputDir); !os.IsNotExist(err) {
		t.Errorf("--check created the output dir (stat err = %v)", err)
	}

	bad := writeFixture(t, "1.0")
	bad.Check = true
	if err := Run(bad); err == nil {
		t.Error("check accepted a version that is not X.Y.Z")
	}
}

func TestRunFailsOnAMissingAliasTable(t *testing.T) {
	t.Parallel()

	o := writeFixture(t, "1.0.0")
	o.Aliases = filepath.Join(t.TempDir(), "absent.toml")
	if err := Run(o); err == nil {
		t.Error("Run succeeded without an alias table")
	}
}

func TestGitHubRepoDefault(t *testing.T) {
	t.Parallel()

	if GitHubRepoDefault != "ralvarez-ai/ralvaskills" {
		t.Errorf("GitHubRepoDefault = %q, want ralvarez-ai/ralvaskills", GitHubRepoDefault)
	}
}

func writeAliasFixture(t *testing.T, body string) Options {
	t.Helper()

	o := writeFixture(t, "1.0.0")
	if err := os.WriteFile(o.Aliases, []byte(body), 0o600); err != nil {
		t.Fatal(err)
	}
	return o
}

func TestCheckAliasWindows(t *testing.T) {
	t.Parallel()

	cases := []struct {
		name       string
		body       string
		rskVersion string
		wantErr    bool
		wantSub    string
	}{
		{
			name:       "within window",
			body:       "[aliases]\nold-skill = \"demo-skill\"\n[alias_since]\nold-skill = \"3.11.0\"\n",
			rskVersion: "v3.12.0",
		},
		{
			name:       "warn boundary at two minors",
			body:       "[aliases]\nold-skill = \"demo-skill\"\n[alias_since]\nold-skill = \"3.11.0\"\n",
			rskVersion: "v3.13.0",
		},
		{
			name:       "expired after two minors",
			body:       "[aliases]\nold-skill = \"demo-skill\"\n[alias_since]\nold-skill = \"3.11.0\"\n",
			rskVersion: "v3.14.0",
			wantErr:    true,
			wantSub:    "old-skill",
		},
		{
			name:       "missing since fails",
			body:       "[aliases]\nold-skill = \"demo-skill\"\n",
			rskVersion: "v3.11.0",
			wantErr:    true,
			wantSub:    "missing [alias_since]",
		},
		{
			name:       "major bump expires alias",
			body:       "[aliases]\nold-skill = \"demo-skill\"\n[alias_since]\nold-skill = \"3.11.0\"\n",
			rskVersion: "v4.0.0",
			wantErr:    true,
			wantSub:    "old-skill",
		},
	}

	for _, c := range cases {
		t.Run(c.name, func(t *testing.T) {
			t.Parallel()
			o := writeAliasFixture(t, c.body)
			o.Check = true
			o.RSKVersion = c.rskVersion
			err := Run(o)
			if c.wantErr {
				if err == nil {
					t.Fatalf("Run() = nil, want error containing %q", c.wantSub)
				}
				if !strings.Contains(err.Error(), c.wantSub) {
					t.Fatalf("Run() error = %q, want substring %q", err.Error(), c.wantSub)
				}
				return
			}
			if err != nil {
				t.Fatalf("Run() = %v, want nil", err)
			}
		})
	}
}

func TestRetiredEntriesOmittedFromIndexButStillBlocked(t *testing.T) {
	t.Parallel()

	o := writeAliasFixture(t, "[aliases]\n[retired]\nold-demo = \"demo-skill\"\n")
	if err := Run(o); err != nil {
		t.Fatalf("Run() = %v, want nil", err)
	}
	raw, err := os.ReadFile(filepath.Join(o.OutputDir, indexFileName))
	if err != nil {
		t.Fatal(err)
	}
	var idx Index
	if err = json.Unmarshal(raw, &idx); err != nil {
		t.Fatal(err)
	}
	if len(idx.Aliases) != 0 {
		t.Errorf("index.Aliases = %v, want empty when only [retired] is populated", idx.Aliases)
	}
	retired, err := skill.LoadRetirements(o.Aliases)
	if err != nil {
		t.Fatal(err)
	}
	if err = skill.CheckRetirements("old-demo", retired); err == nil {
		t.Error("CheckRetirements(\"old-demo\") = nil, want rejection")
	}
}
