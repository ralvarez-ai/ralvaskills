package main

import (
	"context"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strings"

	"github.com/spf13/cobra"

	"go.ralva.dev/lib/term"

	"go.ralva.dev/ralvaskills/v3/internal/cmdx"
	"go.ralva.dev/ralvaskills/v3/internal/config"
	"go.ralva.dev/ralvaskills/v3/internal/install"
	"go.ralva.dev/ralvaskills/v3/internal/manifest"
	projectsetup "go.ralva.dev/ralvaskills/v3/internal/project"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
	"go.ralva.dev/ralvaskills/v3/internal/source"
	"go.ralva.dev/ralvaskills/v3/internal/sources"
	"go.ralva.dev/ralvaskills/v3/internal/tool"
)

type syncLink struct {
	skill  skill.Skill
	target string
}

var syncCmd = &cobra.Command{
	Use:   "sync",
	Short: "Reconcile the project's installed skills and tool configuration.",
	Long: `Recreate missing skill links for the tools selected in rsk.mod, using
the exact versions in rsk.lock. Refresh pinned instructions. Use --mcp to also
register the rsk MCP server with each configured client.

Existing links to another target and user-owned files are reported as conflicts.
Locked registry skills must already be cached; sync does not update skills.

A lock may name a git source this machine has not registered. sync asks before
contacting it (the lock never opens a source on its own); in CI pass
--trust @owner/repo. This machine's own transport is used, whatever the lock holds.`,
	Args: cobra.NoArgs,
	RunE: runSync,
}

func runSync(cmd *cobra.Command, _ []string) error {
	rskDir, err := manifest.ProjectFolderPath()
	if err != nil {
		return err
	}
	m, err := manifest.ReadMod(rskDir)
	if err != nil {
		return err
	}
	lock, err := manifest.ReadLock(rskDir)
	if err != nil {
		return err
	}
	cfg, err := config.Load()
	if err != nil {
		return fmt.Errorf("load rsk config: %w", err)
	}
	project := filepath.Dir(rskDir)
	trustIDs, err := cmd.Flags().GetStringSlice(flagTrust)
	if err != nil {
		return err
	}
	approved, err := approveLockSources(cmd, lock, trustIDs)
	if errors.Is(err, errImplicitDeclined) {
		fmt.Fprintln(cmd.OutOrStdout(), messageAborted)
		return nil
	}
	if err != nil {
		return err
	}
	links, err := planSyncLinks(cmd.Context(), project, m, lock, cfg, approved...)
	if err != nil {
		return err
	}
	mcp, err := prepareSyncMCP(cmd, project, m.Tools)
	if err != nil {
		return err
	}
	out := cmd.OutOrStdout()
	for i := range links {
		link := &links[i]
		fmt.Fprintf(out, "link %s -> %s\n", filepath.Join(link.target, link.skill.Name), link.skill.Path)
	}
	printSyncConfigPlan(out, m.Tools, mcp)
	if cmdx.Bool(cmd, cmdx.FlagDryRun) {
		return nil
	}
	if !term.Confirm(cmd, cmdx.Bool(cmd, cmdx.FlagYes), term.StdioIsTerminal(), promptProceed) {
		fmt.Fprintln(out, messageAborted)
		return nil
	}
	for i := range links {
		if err = skill.Link(links[i].skill, links[i].target); err != nil {
			return err
		}
	}
	if err = install.SyncPinnedAllTools(rskDir, m); err != nil {
		return fmt.Errorf("sync pinned instructions: %w", err)
	}
	if mcp {
		notes, mcpErr := projectsetup.RegisterMCP(project, m.Tools)
		printNotices(out, notes)
		if mcpErr != nil {
			return fmt.Errorf("sync MCP registration: %w", mcpErr)
		}
	}
	fmt.Fprintln(out, "Project synchronization complete.")
	return nil
}

func printSyncConfigPlan(out io.Writer, ids []tool.ID, mcp bool) {
	fmt.Fprintln(out, "reconcile .rsk/SKILLS.md and pinned instructions for configured clients")
	for _, id := range ids {
		switch id {
		case tool.ClaudeID:
			fmt.Fprintln(out, "check AGENTS.md, CLAUDE.md, and .rsk/CLAUDE.md")
		case tool.OpenCodeID:
			fmt.Fprintln(out, "check opencode.json instructions")
		default:
			fmt.Fprintf(out, "check %s: skills are discovered on demand\n", id)
		}
	}
	if mcp {
		for _, id := range ids {
			if id == tool.ClaudeID {
				fmt.Fprintln(out, "check claude-code MCP registration (.mcp.json and CLAUDE.md)")
				continue
			}
			if id == tool.CodexID {
				fmt.Fprintln(out, "check codex MCP registration (.codex/config.toml)")
				continue
			}
			if id == tool.OpenCodeID {
				fmt.Fprintln(out, "check opencode MCP registration (opencode.json)")
				continue
			}
			if file, ok := tool.ProjectMCPFile(id); ok {
				fmt.Fprintf(out, "check %s MCP registration (%s)\n", id, file)
			}
		}
	}
}

func prepareSyncMCP(cmd *cobra.Command, project string, ids []tool.ID) (bool, error) {
	mcp := cmdx.Bool(cmd, flagMCP)
	if !cmd.Flags().Changed(flagMCP) {
		var err error
		mcp, err = tool.ProjectHasMCP(project, ids)
		if err != nil {
			return false, err
		}
	}
	if !mcp {
		return false, nil
	}
	if err := checkSyncMCPExecutable(cmd.Context(), ids); err != nil {
		return false, err
	}
	if err := tool.PreflightMCP(project, ids); err != nil {
		return false, err
	}
	return true, nil
}

func checkSyncMCPExecutable(ctx context.Context, ids []tool.ID) error {
	path, err := exec.LookPath("rsk")
	if err != nil {
		return fmt.Errorf("rsk must be on PATH to sync MCP registration: %w", err)
	}
	for _, id := range ids {
		if id == tool.CodexID || id == tool.OpenCodeID {
			output, runErr := exec.CommandContext(ctx, path, "mcp", "--help").Output()
			if runErr != nil || !strings.Contains(string(output), "--read-only") {
				return fmt.Errorf("%s does not support read-only MCP mode; upgrade rsk before syncing MCP", path)
			}
			break
		}
	}
	return nil
}

func planSyncLinks(
	ctx context.Context,
	project string,
	m manifest.Mod,
	lock manifest.Lock,
	cfg config.Config,
	implicit ...sources.Entry,
) ([]syncLink, error) {
	locked := make(map[string]manifest.LockEntry, len(lock.Skills))
	for _, entry := range lock.Skills {
		if _, exists := locked[entry.Name]; exists {
			return nil, fmt.Errorf("duplicate lock entry for %q", entry.Name)
		}
		locked[entry.Name] = entry
	}
	names := make([]string, 0, len(m.Skills))
	for name := range m.Skills {
		names = append(names, name)
	}
	sort.Strings(names)
	var links []syncLink
	for _, name := range names {
		entry, ok := locked[name]
		if !ok {
			return nil, fmt.Errorf("%s has no lock entry; restore rsk.lock before syncing", name)
		}
		s, err := lockedSyncSkill(ctx, entry, cfg, implicit)
		if err != nil {
			return nil, err
		}
		for _, target := range install.ProjectSkillsDirs(project, m) {
			missing, checkErr := syncLinkMissing(filepath.Join(target, name), s.Path)
			if checkErr != nil {
				return nil, checkErr
			}
			if missing {
				links = append(links, syncLink{skill: s, target: target})
			}
		}
	}
	return links, nil
}

func lockedSyncSkill(
	ctx context.Context, entry manifest.LockEntry, cfg config.Config, implicit []sources.Entry,
) (skill.Skill, error) {
	if err := skill.ValidateName(entry.Name); err != nil {
		return skill.Skill{}, err
	}
	if entry.Source.UsesGit() {
		return restoreGitEntry(ctx, entry, cfg, implicit)
	}
	if entry.Source != skill.SourceOfficial &&
		(entry.Version == "" || filepath.Base(entry.Version) != entry.Version ||
			entry.Version == "." || entry.Version == "..") {
		return skill.Skill{}, fmt.Errorf("invalid locked version for %s", entry.Name)
	}
	var s skill.Skill
	var err error
	switch entry.Source {
	case skill.SourceRegistry:
		s = skill.Skill{Name: entry.Name, Version: entry.Version, Source: entry.Source,
			Path: filepath.Join(cfg.RegistryCache(), entry.Name, entry.Version)}
	case skill.SourceLocal:
		s, err = findIn(ctx, cfg.LocalSpec(), cfg, entry.Name)
	default:
		return skill.Skill{}, fmt.Errorf("unsupported source for %s: %s", entry.Name, entry.Source)
	}
	if err != nil {
		return skill.Skill{}, err
	}
	actualVersion, err := skill.ReadVersion(s.Path)
	if err != nil || actualVersion != entry.Version {
		return skill.Skill{}, fmt.Errorf("locked skill %s@%s is unavailable at %s", entry.Name, entry.Version, s.Path)
	}
	return s, nil
}

// restoreGitEntry restores a skill whose lock entry names a git source: a
// declared one, or the built-in official one. An entry with a git record is
// restored at its locked commit and checked against its locked tree, through the
// source's own trust gate and never the chain. An official entry written before
// the git transport has no record; it resolves to what the source has now, as it
// always did, and the next update records it.
func restoreGitEntry(
	ctx context.Context, entry manifest.LockEntry, cfg config.Config, implicit []sources.Entry,
) (skill.Skill, error) {
	if entry.Git != nil {
		g := entry.Git
		return sources.Restore(ctx, cfg, sources.ChainOptions{RepoFor: sourceRepoFor, Implicit: implicit},
			entry.Source.Identity(), g.URL, source.LockedSkill{
				Name: entry.Name, Rev: g.Rev, Commit: g.Commit, Tree: g.Tree, Path: g.Path,
			})
	}
	if entry.Source.IsDeclared() {
		return skill.Skill{}, fmt.Errorf("lock entry %s has no git record", entry.Name)
	}
	chain, err := sources.Chain(cfg, sources.ChainOptions{RepoFor: sourceRepoFor})
	if err != nil {
		return skill.Skill{}, err
	}
	official := chain.ByID(skill.OfficialID)
	if len(official) == 0 {
		return skill.Skill{}, errors.New("the official source is not in the chain")
	}
	return official[0].Find(ctx, entry.Name)
}

// findIn resolves name in the single source spec describes. A lock names its
// source, so a locked skill is looked up there and never through the chain.
func findIn(ctx context.Context, spec source.Spec, cfg config.Config, name string) (skill.Skill, error) {
	r, err := source.New(spec, cfg.SourceOptions())
	if err != nil {
		return skill.Skill{}, err
	}
	return r.Find(ctx, name)
}

func syncLinkMissing(path, want string) (bool, error) {
	info, err := os.Lstat(path)
	if os.IsNotExist(err) {
		return true, nil
	}
	if err != nil {
		return false, err
	}
	if !skill.IsLink(info) {
		return false, fmt.Errorf("%s exists and is not an rsk link", path)
	}
	got, err := filepath.EvalSymlinks(path)
	if err != nil {
		return false, fmt.Errorf("resolve %s: %w", path, err)
	}
	expected, err := filepath.EvalSymlinks(want)
	if err != nil {
		return false, err
	}
	if got != expected {
		return false, fmt.Errorf("%s points to %s, not locked skill %s", path, got, expected)
	}
	return false, nil
}
