package mcp_test

import (
	"context"
	"encoding/json"
	"log/slog"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"

	sdk "github.com/modelcontextprotocol/go-sdk/mcp"

	"go.ralva.dev/ralvaskills/v3/internal/config"
	"go.ralva.dev/ralvaskills/v3/internal/git"
	"go.ralva.dev/ralvaskills/v3/internal/manifest"
	"go.ralva.dev/ralvaskills/v3/internal/mcp"
	"go.ralva.dev/ralvaskills/v3/internal/resolve"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
	"go.ralva.dev/ralvaskills/v3/internal/source"
	"go.ralva.dev/ralvaskills/v3/internal/source/sourcetest"
	"go.ralva.dev/ralvaskills/v3/internal/sourceops"
	"go.ralva.dev/ralvaskills/v3/internal/sources"
	"go.ralva.dev/ralvaskills/v3/internal/tool"
	"go.ralva.dev/ralvaskills/v3/internal/trust"
)

const sourcesCommit = "cccccccccccccccccccccccccccccccccccccccc"

type sourcesWorld struct {
	dir     string
	global  string
	session *sdk.ClientSession
	repos   map[string]*sourcetest.Repo
	probed  []string
}

// newSourcesWorld is a server whose machine files live in a temp folder and
// whose git sources read an in-memory clone holding "alpha".
func newSourcesWorld(t *testing.T, readOnly bool) *sourcesWorld {
	t.Helper()
	w := &sourcesWorld{dir: t.TempDir(), repos: map[string]*sourcetest.Repo{}}
	w.global = filepath.Join(w.dir, "global")
	repo := filepath.Join(w.dir, "repo")
	writeSkill(t, filepath.Join(repo, "skills", "local-one"), "local-one", "1.0.0", "A local skill.")
	w.session = newSession(t, mcp.Deps{
		Cfg: config.Config{
			RepoPath:           repo,
			GlobalTargets:      map[string]string{"claude-code": w.global},
			DefaultTargetScope: "claude-code",
			OfficialCache:      filepath.Join(w.dir, "cache", "anthropic"),
		},
		SourcesPath: filepath.Join(w.dir, "sources.json"),
		TrustPath:   filepath.Join(w.dir, "trust.json"),
		ReadOnly:    readOnly,
		RepoFor: func(spec source.Spec) source.RepoOps {
			repo := &sourcetest.Repo{Commit: sourcesCommit, Skills: map[string]string{"alpha": "1.0.0"}}
			w.repos[spec.ID] = repo
			return repo
		},
		LsRemote: func(_ context.Context, remote git.RemoteURL, _ string) (string, error) {
			w.probed = append(w.probed, remote.String())
			return sourcesCommit, nil
		},
		Logger: slog.New(slog.DiscardHandler), Version: "test",
	})
	return w
}

func (w *sourcesWorld) call(t *testing.T, name string, args map[string]any, out any) *sdk.CallToolResult {
	t.Helper()
	res := callTool(t, w.session, name, args)
	if out != nil && !res.IsError {
		decode(t, res.StructuredContent, out)
	}
	return res
}

// fetched lists the sources whose remote was actually contacted.
func (w *sourcesWorld) fetched() []string {
	var ids []string
	for id, repo := range w.repos {
		if len(repo.Fetches) > 0 {
			ids = append(ids, id)
		}
	}
	return ids
}

func (w *sourcesWorld) exists(name string) bool {
	_, err := os.Stat(filepath.Join(w.dir, name))
	return err == nil
}

func (w *sourcesWorld) grant(t *testing.T) {
	t.Helper()
	grants := trust.Grant(trust.File{}, "@acme/skills", "git@github.com:acme/skills.git", time.Now())
	if err := trust.Save(filepath.Join(w.dir, "trust.json"), grants); err != nil {
		t.Fatal(err)
	}
}

func errorText(res *sdk.CallToolResult) string {
	var b strings.Builder
	for _, c := range res.Content {
		if tc, ok := c.(*sdk.TextContent); ok {
			b.WriteString(tc.Text)
		}
	}
	return b.String()
}

func TestAddSourceRegistersUntrustedAndGrantsNothing(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)

	var preview sourceops.Change
	res := w.call(t, "add_source", map[string]any{"target": "@acme/skills", "dry_run": true}, &preview)
	if res.IsError || preview.Applied || !preview.DryRun || preview.Source.Trust != sourceops.TrustNone ||
		!strings.Contains(preview.Next, "rsk source trust @acme/skills") {
		t.Fatalf("preview = %+v (error %v)", preview, errorText(res))
	}
	if w.exists("sources.json") {
		t.Fatal("a dry run wrote sources.json")
	}

	var done sourceops.Change
	if res = w.call(
		t,
		"add_source",
		map[string]any{"target": "@acme/skills", "roots": []string{"skills"}},
		&done,
	); res.IsError {
		t.Fatal(errorText(res))
	}
	if !done.Applied || !w.exists("sources.json") || w.exists("trust.json") {
		t.Errorf(
			"done = %+v, sources.json = %v, trust.json = %v",
			done,
			w.exists("sources.json"),
			w.exists("trust.json"),
		)
	}
	if res = w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil); !res.IsError {
		t.Error("a source was added twice")
	}
	for _, hostile := range []string{"ext::sh -c id", "-oProxyCommand=x", "file:///etc"} {
		if res = w.call(t, "add_source", map[string]any{"target": hostile, "id": "@a/b"}, nil); !res.IsError {
			t.Errorf("add_source accepted %q", hostile)
		}
	}
	if len(w.fetched())+len(w.probed) != 0 {
		t.Errorf("adding a source contacted %v %v", w.fetched(), w.probed)
	}
}

func TestNoToolTakesATrustFlagASecretOrAConfirmation(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	tools, err := w.session.ListTools(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	forbidden := []string{
		"trust",
		"yes",
		"token",
		"secret",
		"password",
		"credential",
		"auth",
		"key",
		"private",
		"confirm",
		"force",
	}
	for _, tool := range tools.Tools {
		data, marshalErr := json.Marshal(tool.InputSchema)
		if marshalErr != nil {
			t.Fatal(marshalErr)
		}
		var schema struct {
			Properties map[string]any `json:"properties"`
		}
		if err = json.Unmarshal(data, &schema); err != nil {
			t.Fatal(err)
		}
		for prop := range schema.Properties {
			for _, bad := range forbidden {
				if strings.Contains(strings.ToLower(prop), bad) {
					t.Errorf("%s takes a %q parameter", tool.Name, prop)
				}
			}
		}
	}
}

func TestMutatingSourceToolsForceApprovalAndReadOnlyOnesDoNot(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	tools, err := w.session.ListTools(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range []string{"add_source", "remove_source", "install_skills"} {
		got := findTool(t, tools.Tools, name)
		if v, ok := got.Meta["anthropic/requiresUserInteraction"].(bool); !ok || !v || got.Annotations.ReadOnlyHint {
			t.Errorf("%s does not force approval: %+v", name, got.Meta)
		}
	}
	for _, name := range []string{"list_sources", "test_source", "scan_source", "resolve_reference", "project_profile", "search_skills"} {
		got := findTool(t, tools.Tools, name)
		if !got.Annotations.ReadOnlyHint || got.Meta["anthropic/requiresUserInteraction"] != nil {
			t.Errorf("%s is not plainly read-only: %+v", name, got)
		}
	}

	ro := newSourcesWorld(t, true)
	tools, err = ro.session.ListTools(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	got := make([]string, len(tools.Tools))
	for i, tool := range tools.Tools {
		got[i] = tool.Name
	}
	slices.Sort(got)
	want := []string{
		"list_sources",
		"project_profile",
		"resolve_reference",
		"scan_source",
		"search_skills",
		"test_source",
	}
	if !slices.Equal(got, want) {
		t.Errorf("read-only tools = %v, want %v", got, want)
	}
}

func TestRegisteredToolsAreTheOnesTheParityTestKnows(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	tools, err := w.session.ListTools(t.Context(), nil)
	if err != nil {
		t.Fatal(err)
	}
	got := make([]string, len(tools.Tools))
	for i, tool := range tools.Tools {
		got[i] = tool.Name
	}
	slices.Sort(got)
	want := mcp.ToolNames()
	slices.Sort(want)
	if !slices.Equal(got, want) {
		t.Errorf("registered %v, ToolNames %v", got, want)
	}
}

func TestListAndRemoveSource(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)
	w.grant(t)

	var list struct {
		Sources []sourceops.View `json:"sources"`
	}
	w.call(t, "list_sources", nil, &list)
	trustOf := map[string]string{}
	for _, v := range list.Sources {
		trustOf[v.ID] = v.Trust
	}
	if trustOf["@acme/skills"] != sourceops.TrustTrusted || trustOf["@anthropics/skills"] != sourceops.TrustBuiltIn {
		t.Errorf("sources = %v", trustOf)
	}

	var preview sourceops.Change
	w.call(t, "remove_source", map[string]any{"id": "@acme/skills", "dry_run": true}, &preview)
	if preview.Applied || !w.exists("trust.json") {
		t.Fatalf("a dry run removed something: %+v", preview)
	}
	if res := w.call(t, "remove_source", map[string]any{"id": "@acme/skills"}, nil); res.IsError {
		t.Fatal(errorText(res))
	}
	w.call(t, "list_sources", nil, &list)
	for _, v := range list.Sources {
		if v.ID == "@acme/skills" {
			t.Error("the source is still listed")
		}
	}
	if res := w.call(t, "remove_source", map[string]any{"id": "@acme/skills"}, nil); !res.IsError {
		t.Error("removing an undeclared source succeeded")
	}
}

func TestTestSourceNamesTheTrustCommandAndNeverContactsAnUntrustedHost(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)

	res := w.call(t, "test_source", map[string]any{"id": "@acme/skills"}, nil)
	if !res.IsError || !strings.Contains(errorText(res), "rsk source trust @acme/skills") || len(w.probed) != 0 {
		t.Fatalf("untrusted: isError=%v text=%q probed=%v", res.IsError, errorText(res), w.probed)
	}

	w.grant(t)
	var out sourceops.TestResult
	if res = w.call(t, "test_source", map[string]any{"id": "@acme/skills"}, &out); res.IsError || !out.Reachable ||
		out.Commit != sourcesCommit || len(w.probed) != 1 {
		t.Errorf("trusted: %+v %v", out, errorText(res))
	}
}

func TestScanSourceShowsClashesAndRefusesWhatItWouldHaveToCloneBlind(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	root := t.TempDir()
	writeSkill(t, filepath.Join(root, "a", "same"), "same", "1.0.0", "x")
	writeSkill(t, filepath.Join(root, "b", "same"), "same", "1.0.0", "x")
	writeSkill(t, filepath.Join(root, "fine"), "fine", "1.0.0", "x")

	var out sourceops.ScanOutcome
	if res := w.call(t, "scan_source", map[string]any{"target": root}, &out); res.IsError || len(out.Clashes) != 1 ||
		len(out.Skills) != 1 {
		t.Fatalf("scan = %+v %v", out, errorText(res))
	}
	if res := w.call(t, "scan_source", map[string]any{"target": "@acme/skills"}, nil); !res.IsError ||
		!strings.Contains(errorText(res), "rsk source add @acme/skills") || len(w.fetched()) != 0 {
		t.Errorf("an unregistered repository was scanned: %q reached %v", errorText(res), w.fetched())
	}
	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)
	if res := w.call(
		t,
		"scan_source",
		map[string]any{"target": "@acme/skills"},
		nil,
	); !res.IsError ||
		len(w.fetched()) != 0 {
		t.Errorf("an untrusted repository was scanned: %q reached %v", errorText(res), w.fetched())
	}
}

func TestResolveReferenceExplainsWithoutOpeningAnUnregisteredSource(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)

	var out resolve.Result
	res := w.call(t, "resolve_reference", map[string]any{"reference": "@acme/skills/alpha"}, &out)
	if res.IsError || out.Status != resolve.UnknownSource ||
		!strings.Contains(out.Message, "git@github.com:acme/skills.git") {
		t.Fatalf("out = %+v %v", out, errorText(res))
	}
	if len(w.fetched())+len(w.probed) != 0 {
		t.Errorf("resolving an unregistered reference contacted %v %v", w.fetched(), w.probed)
	}

	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)
	w.grant(t)
	if res = w.call(t, "resolve_reference", map[string]any{"reference": "@acme/skills/alpha"}, &out); res.IsError ||
		out.Status != resolve.Resolved || out.Skill == nil || out.Skill.Commit != sourcesCommit {
		t.Errorf("registered: %+v %v", out, errorText(res))
	}
	if res = w.call(t, "resolve_reference", map[string]any{"reference": "@bad"}, nil); !res.IsError {
		t.Error("a malformed reference was accepted")
	}
}

func TestInstallSkillsUsesATrustedDeclaredSourceAndStillRefusesTheRest(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)

	res := w.call(t, "install_skills", map[string]any{"names": []string{"@acme/skills/alpha"}, "scope": "global"}, nil)
	if !res.IsError || !strings.Contains(errorText(res), "rsk source trust @acme/skills") {
		t.Fatalf("an untrusted source installed: %q", errorText(res))
	}

	w.grant(t)
	if res = w.call(
		t,
		"install_skills",
		map[string]any{"names": []string{"@acme/skills/alpha"}, "scope": "global"},
		nil,
	); res.IsError {
		t.Fatalf("a trusted declared source was refused: %q", errorText(res))
	}
	if _, err := os.Lstat(filepath.Join(w.global, "alpha")); err != nil {
		t.Errorf("not linked: %v", err)
	}
	if res = w.call(
		t,
		"install_skills",
		map[string]any{"names": []string{"@other/repo/alpha"}, "scope": "global"},
		nil,
	); !res.IsError {
		t.Error("an unregistered source installed")
	}
}

func TestProjectProfileListsTheConfiguredSources(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil)
	var out mcp.ProjectProfileOut
	if res := w.call(t, "project_profile", map[string]any{"path": t.TempDir()}, &out); res.IsError {
		t.Fatal(errorText(res))
	}
	if len(out.Sources) != 1 || out.Sources[0].ID != "@acme/skills" || out.Sources[0].Trust != sourceops.TrustNone {
		t.Errorf("sources = %+v, want the declared source and its trust state", out.Sources)
	}
}

// A private source exists on the machine and is trusted, and the MCP server still
// never names it, lists it, resolves through it or installs from it: those
// outputs can end up in a transcript the owner did not mean to share.
func TestThePrivateSourceIsInvisibleOverMCP(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	entry := sources.Entry{
		ID: "@acme/hidden", Type: source.KindGit, URL: "git@github.com:acme/hidden.git", Private: true,
	}
	file, err := sources.Add(sources.File{}, entry)
	if err != nil || sources.Save(filepath.Join(w.dir, "sources.json"), file) != nil {
		t.Fatal(err)
	}
	grants := trust.Grant(trust.File{}, entry.ID, entry.URL, time.Now())
	if err = trust.Save(filepath.Join(w.dir, "trust.json"), grants); err != nil {
		t.Fatal(err)
	}

	var list struct {
		Sources []sourceops.View `json:"sources"`
	}
	w.call(t, "list_sources", nil, &list)
	for _, v := range list.Sources {
		if v.ID == "@acme/hidden" {
			t.Errorf("list_sources names the private source: %+v", v)
		}
	}
	var profile mcp.ProjectProfileOut
	w.call(t, "project_profile", map[string]any{"path": t.TempDir()}, &profile)
	if len(profile.Sources) != 0 {
		t.Errorf("project_profile names %+v", profile.Sources)
	}
	for tool, args := range map[string]map[string]any{
		"test_source":    {"id": "@acme/hidden"},
		"scan_source":    {"target": "@acme/hidden"},
		"remove_source":  {"id": "@acme/hidden"},
		"install_skills": {"names": []string{"@acme/hidden/alpha"}, "scope": "global"},
	} {
		if res := w.call(t, tool, args, nil); !res.IsError {
			t.Errorf("%s reached the private source", tool)
		}
	}
	var res resolve.Result
	w.call(t, "resolve_reference", map[string]any{"reference": "@acme/hidden/alpha"}, &res)
	if res.Status != resolve.UnknownSource {
		t.Errorf("resolve_reference status = %s, want the private source to look unregistered", res.Status)
	}
	if len(w.fetched()) != 0 || len(w.probed) != 0 {
		t.Errorf("the server contacted %v %v", w.fetched(), w.probed)
	}
	if !w.exists("sources.json") {
		t.Error("sources.json is gone")
	}
}

// project_profile reports what a project has installed, and a project can hold
// private pins in its local layer: the profile must not name them.
func TestProjectProfileLeavesThePrivatePinsOut(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)
	project := t.TempDir()
	rsk := filepath.Join(project, ".rsk")
	mod := manifest.Mod{
		Tools: []tool.ID{tool.ClaudeID}, Skills: map[string]string{"public-one": "*", "private-one": "*"},
		Pinned: []string{"public-one", "private-one"}, Local: map[string]bool{"private-one": true},
	}
	mod.SetOrigin("private-one", skill.DeclaredSource("@acme/hidden"))
	lock := manifest.Lock{Skills: []manifest.LockEntry{
		{Name: "public-one", Version: "1.0.0", Source: skill.SourceRegistry},
		{
			Name: "private-one", Version: "1.0.0", Source: skill.DeclaredSource("@acme/hidden"), Local: true,
			Git: &skill.GitRef{
				URL: "git@github.com:acme/hidden.git", Commit: sourcesCommit, Tree: strings.Repeat("e", 40),
				Path: "skills/private-one",
			},
		},
	}}
	if err := manifest.WriteMod(rsk, mod); err != nil || manifest.WriteLock(rsk, lock) != nil {
		t.Fatal(err)
	}

	res := w.call(t, "project_profile", map[string]any{"path": project}, nil)
	if res.IsError {
		t.Fatal(errorText(res))
	}
	data, _ := json.Marshal(res.StructuredContent)
	if strings.Contains(string(data), "private-one") || strings.Contains(string(data), "hidden") {
		t.Errorf("project_profile names the private pin: %s", data)
	}
	var out mcp.ProjectProfileOut
	decode(t, res.StructuredContent, &out)
	if out.Manifest == nil || out.Manifest.Skills != 1 || out.Manifest.Pinned != 1 || len(out.Installed) != 1 {
		t.Errorf("profile = %+v %+v", out.Manifest, out.Installed)
	}
}

func TestSourcesResourceMirrorsListSources(t *testing.T) {
	t.Parallel()
	w := newSourcesWorld(t, false)

	if res := w.call(t, "add_source", map[string]any{"target": "@acme/skills"}, nil); res.IsError {
		t.Fatalf("add_source: %s", errorText(res))
	}

	read, err := w.session.ReadResource(t.Context(), &sdk.ReadResourceParams{URI: "rsk://sources"})
	if err != nil {
		t.Fatalf("ReadResource: %v", err)
	}
	if len(read.Contents) != 1 {
		t.Fatalf("contents = %+v", read.Contents)
	}
	var out mcp.ListSourcesOut
	if err = json.Unmarshal([]byte(read.Contents[0].Text), &out); err != nil {
		t.Fatalf("decode sources resource: %v", err)
	}

	found := false
	for _, s := range out.Sources {
		if s.ID != "@acme/skills" {
			continue
		}
		found = true
		if s.Trust != sourceops.TrustNone {
			t.Errorf("trust = %q, want %q", s.Trust, sourceops.TrustNone)
		}
	}
	if !found {
		t.Fatalf("sources = %+v, want @acme/skills", out.Sources)
	}
}
