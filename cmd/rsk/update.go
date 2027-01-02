package main

import (
	"context"
	"errors"
	"fmt"
	"io"
	"path/filepath"
	"slices"

	"github.com/spf13/cobra"

	"go.ralva.dev/lib/term"

	"go.ralva.dev/ralvaskills/v3/internal/cmdx"
	"go.ralva.dev/ralvaskills/v3/internal/config"
	"go.ralva.dev/ralvaskills/v3/internal/digest"
	rskgit "go.ralva.dev/ralvaskills/v3/internal/git"
	"go.ralva.dev/ralvaskills/v3/internal/install"
	"go.ralva.dev/ralvaskills/v3/internal/manifest"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
	"go.ralva.dev/ralvaskills/v3/internal/source"
	"go.ralva.dev/ralvaskills/v3/internal/tool"
	"go.ralva.dev/ralvaskills/v3/internal/ui"
	updatecheck "go.ralva.dev/ralvaskills/v3/internal/update"
)

var updateCmd = &cobra.Command{
	Use:   "update [name...] [flags]",
	Short: "Pull the latest skills and re-link.",
	Long: `Update installed bundles or skills to their latest versions.

In local-repo mode: runs git pull on the ralvaskills clone (symlinks update
automatically). In registry mode: fetches the latest index and re-downloads any
skills with new versions.

Names are resolved against the catalog: a name that matches a bundle expands
to that bundle's skills; otherwise it's treated as a single skill.

Use --include official (legacy: --official) to also refresh the anthropics/skills cache.

Examples:
  rsk update [name]                # pull latest and re-link (all when no name)
  rsk update                       # local mode: git pull the local clone
  rsk update --include official    # also refresh the anthropics/skills cache
  rsk update grpc-architect        # update one skill
  rsk update docs                  # update everything in the docs bundle
  rsk update go-grpc --global`,
	RunE: func(cmd *cobra.Command, args []string) error {
		inc, err := cmdx.ReadIncludes(cmd, cmdx.IncludePersonal, cmdx.IncludeOfficial)
		if err != nil {
			return err
		}
		forTool, err := forToolFlag(cmd)
		if err != nil {
			return err
		}
		return runUpdate(cmd, updateOpts{
			global:   cmdx.Bool(cmd, cmdx.FlagGlobal),
			dryRun:   cmdx.Bool(cmd, cmdx.FlagDryRun),
			personal: inc.Personal,
			official: inc.Official,
			yes:      cmdx.Bool(cmd, cmdx.FlagYes),
			forTool:  forTool,
		}, args)
	},
}

type updateOpts struct {
	global, dryRun, personal, official, yes bool
	forTool                                 tool.ID
}

func runUpdate(cmd *cobra.Command, opts updateOpts, args []string) error {
	if !opts.global && opts.forTool != "" {
		return fieldError(cmdx.FlagFor, "--for requires --global")
	}

	cfg, err := config.Load()
	if err != nil {
		return fmt.Errorf("%w\n  Run 'rsk init' to set up rsk on this machine", err)
	}

	if opts.official {
		if err = refreshOfficialIndex(cmd, cfg, opts.dryRun); err != nil {
			return err
		}
	}
	if cfg.LocalMode() {
		err = runUpdateLocal(cmd, args, cfg, opts)
	} else {
		err = runUpdateRegistry(cmd, args, cfg, opts)
	}
	if err != nil {
		return err
	}
	return runGitUpdate(cmd, cfg, opts, args)
}

// runUpdateLocal handles update for local-repo mode: git pull of the local clone.
func runUpdateLocal(cmd *cobra.Command, args []string, cfg config.Config, opts updateOpts) error {
	out := cmd.OutOrStdout()

	if opts.dryRun {
		printLocalUpdateDryRun(out, cfg)
		return nil
	}

	if !term.Confirm(cmd, opts.yes, term.StdioIsTerminal(), promptProceed) {
		fmt.Fprintln(out, messageAborted)
		return nil
	}
	fmt.Fprintln(out)

	return applyLocalUpdate(cmd, args, cfg, opts)
}

// printLocalUpdateDryRun previews the git operations a real run would perform.
func printLocalUpdateDryRun(out io.Writer, cfg config.Config) {
	fmt.Fprintln(out)
	ui.Header(out, "Dry run: would run:")
	fmt.Fprintf(out, "  git pull  in  %s\n", cfg.RepoPath)
	fmt.Fprintln(out)
}

// applyLocalUpdate pulls the local repo clone and bumps the project lock, the non-dry-run body of
// runUpdateLocal, run only after the user has confirmed.
func applyLocalUpdate(cmd *cobra.Command, args []string, cfg config.Config, opts updateOpts) error {
	out := cmd.OutOrStdout()
	errOut := cmd.ErrOrStderr()
	ctx := cmd.Context()

	ui.Info(out, fmt.Sprintf("Pulling %s …", cfg.RepoPath))
	if err := rskgit.Pull(ctx, cfg.RepoPath, out); err != nil {
		return fmt.Errorf("git pull (local repo): %w", err)
	}

	// The clone is now current with its remote; refresh the passive
	// update-availability cache so the next bare `rsk` invocation reflects
	// that immediately rather than waiting on the background worker.
	if err := updatecheck.Save(cfg, updatecheck.Result{Mode: updatecheck.ModeLocal}); err != nil {
		ui.Warn(out, fmt.Sprintf("update-check cache: %v", err))
	}

	// If we're in a project, bump rsk.lock entries for any changed skills and
	// re-render the pinned digests from the freshly pulled sources.
	if !opts.global {
		if aliases, aliasErr := localAliases(cfg); aliasErr == nil {
			if _, migrateErr := migrateProjectRenames(out, aliases, opts.dryRun); migrateErr != nil {
				ui.Warn(out, fmt.Sprintf("rename migration: %v", migrateErr))
			}
		}
		if err := bumpLockForProject(cmd, args, cfg); err != nil {
			ui.Warn(out, fmt.Sprintf("update rsk.lock: %v", err))
		}
		refreshPinnedDigest(out, errOut)
	}

	fmt.Fprintln(out)
	ui.Success(out, "Update complete.")
	ui.Info(out, "  Run 'rsk status' to see installed skill versions.")
	return nil
}

// tryRskDir returns the project .rsk directory. Second return is false when
// the caller is not inside a project: no error, just nothing to do.
func tryRskDir() (string, bool) {
	d, err := manifest.ProjectFolderPath()
	return d, err == nil
}

// tryReadMod reads rsk.mod from rskDir. Second return is false on any read
// error (no mod means nothing to bump).
func tryReadMod(rskDir string) (manifest.Mod, bool) {
	m, err := manifest.ReadMod(rskDir)
	return m, err == nil
}

// refreshPinnedDigest re-renders .rsk/SKILLS.md from the pinned skills' current
// DIGEST.md files. The skills are linked, so a pulled digest is already live,
// but SKILLS.md is a rendered copy: without this an updated digest would only
// reach the tool adapters on the next `rsk pin`/`rsk install`. A no-op outside
// a project or when writing fails (warned, not fatal; the update itself
// already succeeded).
func refreshPinnedDigest(out, errOut io.Writer) {
	rskDir, ok := tryRskDir()
	if !ok {
		return
	}
	m, ok := tryReadMod(rskDir)
	if !ok {
		return
	}
	if _, err := digest.SyncLayers(filepath.Dir(rskDir), m.Pinned, m.Local); err != nil {
		ui.Warn(out, fmt.Sprintf("update .rsk/%s: %v", digest.IndexFileName, err))
	}
	warnSkillsIndexBudget(errOut, filepath.Dir(rskDir), m.Pinned)
}

// refreshOfficialIndex fetches the official anthropics/skills source now, so
// the catalog sees what changed upstream even when no official skill is
// installed. Installed official skills are checked by the git pass either way.
func refreshOfficialIndex(cmd *cobra.Command, cfg config.Config, dryRun bool) error {
	out := cmd.OutOrStdout()
	if dryRun {
		fmt.Fprintf(out, "  would refresh %s\n", source.OfficialSkillsURL)
		return nil
	}
	chain, err := sourceChain(cmd, cfg)
	if err != nil {
		return err
	}
	for _, r := range chain.ByID(skill.OfficialID) {
		rf, ok := r.(updatecheck.Refresher)
		if !ok {
			continue
		}
		ui.Info(out, fmt.Sprintf("Refreshing %s …", source.OfficialSkillsURL))
		if err = rf.Refresh(cmd.Context()); err != nil {
			return err
		}
	}
	return nil
}

// runUpdateRegistry handles update for registry mode: fetch the index, compare
// installed skills against latest versions, re-download and re-link any that changed.
func runUpdateRegistry(cmd *cobra.Command, args []string, cfg config.Config, opts updateOpts) error {
	out := cmd.OutOrStdout()
	errOut := cmd.ErrOrStderr()
	ctx := cmd.Context()

	targets, err := install.Targets(cfg, opts.global, opts.forTool)
	if err != nil {
		return err
	}

	reg, index, err := fetchRegistryIndex(ctx, out, cfg)
	if err != nil {
		return err
	}

	renamedOld := applyRenames(cmd, cfg, reg, index, targets, opts, out, errOut)

	// A project's lock is its own record of what is resolved. Read it before
	// deciding what is outdated: a lock that fell behind the links (a restored
	// file, an aborted update) must be repaired, not trusted.
	locked := projectLockedVersions(opts.global)

	namesToCheck, err := registryNamesToCheck(out, args, targets)
	if err != nil {
		return err
	}
	// A bare `rsk update` also checks what the lock tracks: an entry whose link
	// went missing is otherwise invisible. Named skills are checked by name.
	if len(args) == 0 {
		namesToCheck = updatecheck.WithLockedNames(namesToCheck, locked)
	}
	namesToCheck = excludeNames(namesToCheck, renamedOld)

	toUpdate, warnings := updatecheck.FindOutdated(
		ctx, reg, index.Skills, namesToCheck, targets, cfg.RegistryCache(), locked,
	)
	for _, w := range warnings {
		ui.Warn(out, w)
	}
	if len(toUpdate) == 0 {
		saveUpdateCache(out, cfg, nil)
		ui.Info(out, "All installed skills are up to date.")
		return nil
	}

	printRegistryUpdatePlan(out, toUpdate)

	if opts.dryRun {
		saveUpdateCache(out, cfg, updatecheck.Names(toUpdate))
		return nil
	}
	if !term.Confirm(cmd, opts.yes, term.StdioIsTerminal(), promptProceed) {
		fmt.Fprintln(out, messageAborted)
		saveUpdateCache(out, cfg, updatecheck.Names(toUpdate))
		return nil
	}
	fmt.Fprintln(out)

	failed, failedNames := relinkOutdated(out, errOut, toUpdate, targets)

	// Refresh the passive update-availability cache with the actual outcome;
	// after this point only skills that failed to re-link are still
	// outdated, so the next bare `rsk` invocation reflects the truth
	// immediately rather than waiting on the background worker.
	saveUpdateCache(out, cfg, failedNames)

	if failed > 0 {
		return fmt.Errorf("%d skill(s) failed to update", failed)
	}

	// Bump project lock for updated skills (no-op if not in a project).
	if !opts.global {
		if lockErr := bumpLockForProject(cmd, args, cfg); lockErr != nil {
			ui.Warn(out, fmt.Sprintf("update rsk.lock: %v", lockErr))
		}
		refreshPinnedDigest(out, errOut)
	}

	fmt.Fprintln(out)
	ui.Success(out, "Update complete.")
	return nil
}

// fetchRegistryIndex resolves the configured hosted registry source and fetches its index.
func fetchRegistryIndex(ctx context.Context, out io.Writer, cfg config.Config) (*source.Registry, source.Index, error) {
	chain, err := cfg.Sources()
	if err != nil {
		return nil, source.Index{}, err
	}
	reg, ok := chain.Registry()
	if !ok {
		return nil, source.Index{}, errors.New("no hosted registry is configured")
	}

	ui.Info(out, fmt.Sprintf("Fetching index from %s …", cfg.EffectiveRegistryURL()))
	index, err := reg.Index(ctx)
	if err != nil {
		return nil, source.Index{}, fmt.Errorf("fetch registry index: %w", err)
	}
	return reg, index, nil
}

// registryNamesToCheck resolves args to skill names when given, or otherwise
// collects every skill name currently linked in any target dir.
func registryNamesToCheck(out io.Writer, args, targets []string) ([]string, error) {
	if len(args) > 0 {
		catalog, catalogWarn := config.LoadCatalog("")
		if catalogWarn != nil {
			ui.Warn(out, fmt.Sprintf("user catalog: %v", catalogWarn))
		}
		return skillNamesFromArgs(args, catalog)
	}
	return updatecheck.LinkedNames(targets), nil
}

// projectLockedVersions reads the project's rsk.lock and returns each tracked
// skill's recorded version. It returns nil for a global run or outside a
// project: the lock describes one project's resolved state, not the machine's.
func projectLockedVersions(global bool) map[string]string {
	if global {
		return nil
	}
	rskDir, ok := tryRskDir()
	if !ok {
		return nil
	}
	return updatecheck.LockedVersions(rskDir)
}

// printRegistryUpdatePlan renders the name/installed/latest table of skills
// about to be updated.
func printRegistryUpdatePlan(out io.Writer, toUpdate []updatecheck.Pair) {
	fmt.Fprintln(out)
	ui.Header(out, "Skills to update:")
	term.WriteTableStyled(out, []string{headerName, "From", "", "To"},
		term.Rows(toUpdate, updatePlanTable), false, nil, term.TableBorderless, ui.Theme)
	fmt.Fprintln(out)
}

// updatePlanTable projects one update-plan row.
var updatePlanTable = term.Table[updatecheck.Pair]{
	Row: func(u updatecheck.Pair) []any {
		from := u.Installed
		if from == "" {
			from = "?"
		}
		return []any{ui.SkillName(u.Name), ui.SkillVersion(from), ui.Arrow, ui.SkillVersion(u.Latest)}
	},
}

// relinkOutdated re-links each outdated skill wherever it's currently
// linked, reporting (rather than aborting on) a failure so the rest of the
// batch still updates. It returns how many failed and their names.
func relinkOutdated(
	out, errOut io.Writer, toUpdate []updatecheck.Pair, targets []string,
) (failed int, failedNames []string) {
	results := updatecheck.Relink(toUpdate, targets)
	for i := range results {
		r := &results[i]
		if r.Err != nil {
			ui.Failf(errOut, "re-link %s: %v", r.Name, r.Err)
			failed++
			if !slices.Contains(failedNames, r.Name) {
				failedNames = append(failedNames, r.Name)
			}
			continue
		}
		ui.Success(out, fmt.Sprintf("%s  %s  %s  %s",
			ui.SkillName(r.Name),
			ui.SkillVersion(r.Installed),
			ui.Arrow,
			ui.SkillVersion(r.Latest),
		))
	}
	return failed, failedNames
}

// saveUpdateCache refreshes the passive update-availability cache with
// outdated, warning (not failing) on error since this is best-effort.
func saveUpdateCache(out io.Writer, cfg config.Config, outdated []string) {
	result := updatecheck.Result{Mode: updatecheck.ModeRegistry, Outdated: outdated}
	if cacheErr := updatecheck.Save(cfg, result); cacheErr != nil {
		ui.Warn(out, fmt.Sprintf("update-check cache: %v", cacheErr))
	}
}
