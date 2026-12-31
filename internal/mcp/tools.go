package mcp

import (
	"cmp"
	"context"
	"os"
	"path/filepath"
	"slices"
	"strings"

	sdk "github.com/modelcontextprotocol/go-sdk/mcp"

	"go.ralva.dev/lib/mcpserver"

	"go.ralva.dev/ralvaskills/v3/internal"
	"go.ralva.dev/ralvaskills/v3/internal/catalog"
	"go.ralva.dev/ralvaskills/v3/internal/manifest"
	"go.ralva.dev/ralvaskills/v3/internal/sourceops"
)

const (
	defaultSearchLimit = 10
	maxSearchLimit     = 25
	searchNameWeight   = 2

	// requiresUserInteractionKey is the Claude Code tool meta key that forces a
	// permission prompt on every call, regardless of auto-approval modes. The
	// MCP destructiveHint is advisory and does not trigger it.
	requiresUserInteractionKey = "anthropic/requiresUserInteraction"
)

type (
	// ProjectProfileIn is the project_profile tool input.
	ProjectProfileIn struct {
		Path string `json:"path,omitempty" jsonschema:"Project path; defaults to the current directory"`
	}

	// ProjectProfileOut is the project_profile tool output: the detected
	// signals, the skills they propose, and the project's install state.
	ProjectProfileOut struct {
		Signals     []Signal       `json:"signals"`
		Candidates  []Candidate    `json:"candidates"`
		Installed   []InstalledRef `json:"installed"`
		ProjectRoot string         `json:"project_root"`
		Manifest    *ManifestState `json:"manifest,omitempty"`

		// Sources are the sources the user declared and whether each is trusted:
		// an untrusted one cannot be installed from until the user trusts it.
		Sources []sourceops.View `json:"sources,omitempty"`

		// SuggestedSources proposes external git sources matching the detected
		// stack that are not yet declared. Read-only: nothing is registered or
		// contacted.
		SuggestedSources []SuggestedSource `json:"suggested_sources,omitempty"`
	}

	// SuggestedSource recommends a declared git source for the detected stack.
	SuggestedSource struct {
		ID         string `json:"id"`
		Reason     string `json:"reason"`
		AddCommand string `json:"add_command"`
	}

	// InstalledRef is one skill already present in the project manifest.
	InstalledRef struct {
		Name     string `json:"name"`
		Version  string `json:"version"`
		Pinned   bool   `json:"pinned"`
		Personal bool   `json:"personal"`
	}

	// ManifestState summarizes the project's rsk.mod, when it exists.
	ManifestState struct {
		Skills int  `json:"skills"`
		Pinned int  `json:"pinned"`
		Exists bool `json:"exists"`
	}

	// SearchSkillsIn is the search_skills tool input.
	SearchSkillsIn struct {
		Query string `json:"query"`
		Limit int    `json:"limit,omitempty" jsonschema:"Defaults to 10, at most 25"`
	}

	// SearchSkillsOut is the search_skills tool output. It is an object rather
	// than a bare array: some clients reject a top-level array structured result.
	SearchSkillsOut struct {
		Candidates []Candidate `json:"candidates"`
	}
)

func registerTools(srv *sdk.Server, deps Deps) {
	sdk.AddTool(srv, &sdk.Tool{
		Name:  "project_profile",
		Title: "Project profile",
		Description: "Detect this project's stack from its files and propose the " +
			"ralvaskills skills that apply. Call it before scaffolding or a " +
			"non-trivial change. Read-only.",
		Annotations: mcpserver.ReadOnlyAnnotations("Project profile", false),
	}, profileHandler(deps))

	sdk.AddTool(srv, &sdk.Tool{
		Name:  "search_skills",
		Title: "Search skills",
		Description: "Search the ralvaskills catalog by keyword. Use it to find a " +
			"skill by name or intent when project_profile does not name one. " +
			"Read-only.",
		Annotations: mcpserver.ReadOnlyAnnotations("Search skills", false),
	}, searchHandler(deps))
	registerSourceReaders(srv, deps)
	if deps.ReadOnly {
		return
	}

	installTool := &sdk.Tool{
		Name:  "install_skills",
		Title: "Install skills",
		Description: "Install one or more skills or bundles into this project by " +
			"name, resolving them through the ralvaskills catalog. Writes symlinks " +
			"and the project manifest. Approval depends on the client configuration.",
		Annotations: mcpserver.WriteAnnotations("Install skills", true, false, false),
	}
	installTool.Meta = sdk.Meta{requiresUserInteractionKey: true}
	sdk.AddTool(srv, installTool, installHandler(deps))
	registerSourceWriters(srv, deps)
}

func profileHandler(deps Deps) sdk.ToolHandlerFor[ProjectProfileIn, ProjectProfileOut] {
	return func(
		ctx context.Context, _ *sdk.CallToolRequest, in ProjectProfileIn,
	) (*sdk.CallToolResult, ProjectProfileOut, error) {
		root := in.Path
		if root == "" {
			root = "."
		}

		prof, err := Scan(ctx, root)
		if err != nil {
			errMsg := mcpserver.ErrorMsg{Public: "could not profile the project"}
			return nil, ProjectProfileOut{}, errMsg.ToolError(deps.Logger, err)
		}
		return nil, buildProfile(ctx, deps, prof), nil
	}
}

func searchHandler(deps Deps) sdk.ToolHandlerFor[SearchSkillsIn, SearchSkillsOut] {
	return func(
		ctx context.Context, _ *sdk.CallToolRequest, in SearchSkillsIn,
	) (*sdk.CallToolResult, SearchSkillsOut, error) {
		entries, err := deps.catalog(ctx)
		if err != nil {
			errMsg := mcpserver.ErrorMsg{Public: "could not search the skill catalog"}
			return nil, SearchSkillsOut{}, errMsg.ToolError(deps.Logger, err)
		}
		out := SearchSkillsOut{Candidates: searchCatalog(entries, in.Query, clampLimit(in.Limit))}
		return nil, out, nil
	}
}

func clampLimit(limit int) int {
	switch {
	case limit <= 0:
		return defaultSearchLimit
	case limit > maxSearchLimit:
		return maxSearchLimit
	default:
		return limit
	}
}

// buildProfile enriches the deterministic scan with catalog and manifest state.
// A catalog failure is non-fatal: the signals still answer the question, only
// the latest/installed annotations are missing.
func buildProfile(ctx context.Context, deps Deps, prof Profile) ProjectProfileOut {
	out := ProjectProfileOut{
		ProjectRoot: prof.Root,
		Signals:     prof.Signals,
		Candidates:  prof.Candidates,
	}

	if entries, err := deps.catalog(ctx); err == nil {
		byName := make(map[string]catalog.Entry, len(entries))
		for _, e := range entries {
			byName[e.Name] = e
		}
		out.Candidates = enrichCandidates(prof.Candidates, byName)
	}

	mod, lock, state := readProjectState(prof.Root)
	out.Manifest = state
	out.Sources = declaredSources(deps)
	out.SuggestedSources = suggestedSources(prof.Signals, out.Sources)
	out.Installed = installedRefs(lock, mod)

	installed := make(map[string]struct{}, len(lock.Skills))
	for _, le := range lock.Skills {
		installed[le.Name] = struct{}{}
	}
	for i := range out.Candidates {
		if _, ok := installed[out.Candidates[i].Skill]; ok {
			out.Candidates[i].Installed = true
		}
	}
	return out
}

const (
	androidSkillsID     = "@android/skills"
	androidSkillsAddCmd = "rsk source add " + androidSkillsID
	androidSkillsReason = "Official Android diagnostic, security, migration, and edge-to-edge skills complement android-architect."
	kotlinSkillsID      = "@kotlin/kotlin-agent-skills"
	kotlinSkillsAddCmd  = "rsk source add " + kotlinSkillsID
	kotlinSkillsReason  = "Official Kotlin and KMP agent skills complement kotlin-architect."
)

type suggestedSourceRule struct {
	signal     SignalKind
	id         string
	reason     string
	addCommand string
}

var suggestedSourceRules = []suggestedSourceRule{
	{
		signal:     SignalFrameworkAndroid,
		id:         androidSkillsID,
		reason:     androidSkillsReason,
		addCommand: androidSkillsAddCmd,
	},
	{
		signal:     SignalLanguageKotlin,
		id:         kotlinSkillsID,
		reason:     kotlinSkillsReason,
		addCommand: kotlinSkillsAddCmd,
	},
}

// suggestedSources proposes undeclared external git sources matching detected
// stack signals. It stays read-only: adding and trusting always stay with the
// user in a terminal.
func suggestedSources(detected []Signal, declared []sourceops.View) []SuggestedSource {
	have := make(map[string]bool, len(declared))
	for i := range declared {
		have[declared[i].ID] = true
	}
	kinds := make(map[SignalKind]bool, len(detected))
	for _, s := range detected {
		kinds[s.Kind] = true
	}

	var out []SuggestedSource
	for _, rule := range suggestedSourceRules {
		if kinds[rule.signal] && !have[rule.id] {
			out = append(out, SuggestedSource{
				ID:         rule.id,
				Reason:     rule.reason,
				AddCommand: rule.addCommand,
			})
		}
	}
	return out
}

// enrichCandidates drops personal skills and fills Latest from the catalog.
func enrichCandidates(candidates []Candidate, byName map[string]catalog.Entry) []Candidate {
	out := make([]Candidate, 0, len(candidates))
	for _, c := range candidates {
		entry, ok := byName[c.Skill]
		if ok && entry.Personal {
			continue
		}
		if ok {
			c.Latest = entry.Latest
		}
		out = append(out, c)
	}
	return out
}

// readProjectState reads the project's rsk.mod/rsk.lock if present. A missing
// manifest is not an error: it just means the project does not use rsk yet.
func readProjectState(projectRoot string) (manifest.Mod, manifest.Lock, *ManifestState) {
	rskDir := filepath.Join(projectRoot, internal.ProjectFolderName)
	if _, err := os.Stat(manifest.ModPath(rskDir)); err != nil {
		return manifest.Mod{}, manifest.Lock{}, &ManifestState{}
	}

	mod, err := manifest.ReadMod(rskDir)
	if err != nil {
		return manifest.Mod{}, manifest.Lock{}, &ManifestState{Exists: true}
	}
	lock, lockErr := manifest.ReadLock(rskDir)
	if lockErr != nil {
		// A malformed lock must not break profiling; report no installs.
		lock = manifest.Lock{}
	}
	mod, lock = withoutLocal(mod, lock)
	return mod, lock, &ManifestState{
		Exists: true,
		Skills: len(mod.Skills),
		Pinned: len(mod.Pinned),
	}
}

// withoutLocal drops the skills from a private source: the profile reaches an
// agent's transcript, and the local layer exists to keep those names out of it.
func withoutLocal(mod manifest.Mod, lock manifest.Lock) (manifest.Mod, manifest.Lock) {
	skills := make(map[string]string, len(mod.Skills))
	for name, constraint := range mod.Skills {
		if !mod.Local[name] {
			skills[name] = constraint
		}
	}
	mod.Skills = skills
	mod.Pinned = slices.DeleteFunc(slices.Clone(mod.Pinned), func(name string) bool { return mod.Local[name] })
	lock.Skills = slices.DeleteFunc(slices.Clone(lock.Skills), func(e manifest.LockEntry) bool { return e.Local })
	return mod, lock
}

func installedRefs(lock manifest.Lock, mod manifest.Mod) []InstalledRef {
	pinned := make(map[string]struct{}, len(mod.Pinned))
	for _, name := range mod.Pinned {
		pinned[name] = struct{}{}
	}

	refs := make([]InstalledRef, 0, len(lock.Skills))
	for _, le := range lock.Skills {
		_, isPinned := pinned[le.Name]
		refs = append(refs, InstalledRef{Name: le.Name, Version: le.Version, Pinned: isPinned})
	}
	return refs
}

// searchCatalog scores catalog entries against the query tokens, weighing a
// name match over a description match, and returns at most limit candidates.
func searchCatalog(entries []catalog.Entry, query string, limit int) []Candidate {
	out := make([]Candidate, 0)
	tokens := strings.Fields(fold(strings.ToLower(query)))
	if len(tokens) == 0 {
		return out
	}

	type hit struct {
		entry catalog.Entry
		score int
	}
	hits := make([]hit, 0, len(entries))
	for _, e := range entries {
		if e.Personal {
			continue
		}

		name := fold(strings.ToLower(e.Name))
		desc := fold(strings.ToLower(e.Description))
		score := 0
		for _, token := range tokens {
			if strings.Contains(name, token) {
				score += searchNameWeight
			}
			if strings.Contains(desc, token) {
				score++
			}
		}
		if score > 0 {
			hits = append(hits, hit{entry: e, score: score})
		}
	}

	slices.SortFunc(hits, func(a, b hit) int {
		if a.score != b.score {
			return cmp.Compare(b.score, a.score)
		}
		return cmp.Compare(a.entry.Name, b.entry.Name)
	})

	for i, h := range hits {
		if i >= limit {
			break
		}
		out = append(out, Candidate{
			Skill:   h.entry.Name,
			Latest:  h.entry.Latest,
			Because: []SignalKind{},
		})
	}
	return out
}

// accentReplacer strips the Spanish accents rsk skill names and descriptions
// use, so a query typed without accents still matches.
var accentReplacer = strings.NewReplacer(
	"á", "a", "é", "e", "í", "i", "ó", "o", "ú", "u", "ü", "u", "ñ", "n",
)

func fold(s string) string {
	return accentReplacer.Replace(s)
}
