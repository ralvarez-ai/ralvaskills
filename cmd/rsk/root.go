// Command rsk manages local and official AI skills for Claude Code and OpenCode.
package main

import (
	"errors"
	"fmt"
	"os"

	"github.com/spf13/cobra"

	"go.ralva.dev/lib/term/cli"

	"go.ralva.dev/ralvaskills/v3/internal/config"
	"go.ralva.dev/ralvaskills/v3/internal/ui"
)

// Cobra group IDs for the root command's sections, in help/picker order.
const (
	groupMachine   = "machine"
	groupProject   = "project"
	groupInstall   = "install"
	groupPinning   = "pinning"
	groupToolsConf = "tools"
	groupSources   = "sources"
	groupViews     = "views"
	groupOther     = "other"
)

// rootGroups are the root command's help sections, in display order. The TUI
// picker orders its top-level rows by the same list.
var rootGroups = []*cobra.Group{
	{ID: groupMachine, Title: "Machine setup:"},
	{ID: groupProject, Title: "Project lifecycle:"},
	{ID: groupInstall, Title: "Install / uninstall / update (use --global for system-wide):"},
	{ID: groupPinning, Title: "Project pinning (auto-import into each tool's project config):"},
	{ID: groupToolsConf, Title: "Tool configuration:"},
	{ID: groupSources, Title: "Skill sources (git repositories and directories):"},
	{ID: groupViews, Title: "Read-only views:"},
	{ID: groupOther, Title: "Other:"},
}

var rootCmd = newRootCmd()

// rootRunE is a bare `rsk`: the interactive session on a TTY, the banner and
// help otherwise.
func rootRunE(cmd *cobra.Command, _ []string) error {
	notice := updateNotice()
	maybeSpawnUpdateCheck()

	if !ui.IsTTY() {
		return printHome(cmd, notice)
	}
	return ui.RunSession(cmd.Context(), ui.SessionOptions{
		Root:     cmd.Root(),
		Runnable: sessionRunnable,
		Notice:   notice,
	})
}

// sessionRunnable offers a command in the interactive picker unless it is
// cobra's own help/completion machinery or `init`, whose setup wizard prompts
// on the terminal, which the session owns while it runs.
func sessionRunnable(cmd *cobra.Command) bool {
	top := cmd
	for top.HasParent() && top.Parent().HasParent() {
		top = top.Parent()
	}
	switch top.Name() {
	case "help", "completion", mcpCmd.Name(), initCmd.Name():
		return false
	}
	// Trusting a source is a decision only a person at a terminal may make; the
	// session owns the terminal while it runs, so it never offers it.
	if cmd == canonicalSource.trust {
		return false
	}
	return true
}

// printHome prints the plain banner + cobra help shown for a bare `rsk`
// invocation outside a TTY (pipes, CI, scripts). notice, when non-empty, is
// an updates-available flag printed above the banner.
func printHome(cmd *cobra.Command, notice string) error {
	if notice != "" {
		ui.Warn(cmd.OutOrStdout(), notice)
	}
	if _, err := fmt.Fprintln(cmd.OutOrStdout(), ui.Banner()); err != nil {
		return fmt.Errorf("write banner: %w", err)
	}
	return cmd.Help()
}

func newRootCmd() *cobra.Command {
	cmd := cli.NewRoot(cli.RootConfig{
		Use:   "rsk",
		Short: "Manage ralvaskills: install, update, and check AI skill bundles.",
		Long:  "rsk manages your local and official AI skills for Claude Code and OpenCode.",
	})
	cmd.RunE = rootRunE

	pf := cmd.PersistentFlags()
	pf.Bool("no-color", false, "disable color output")
	pf.String("config", "", "rsk config directory (default: $RSK_CONFIG_HOME or ~/.config/rsk)")
	pf.BoolP("verbose", "v", false, "print diagnostic detail")
	pf.BoolP("quiet", "q", false, "suppress informational output")
	pf.Bool(flagOffline, false, "answer from cached source indexes and never contact a git remote")

	cmd.PersistentPreRunE = rootPersistentPreRunE
	cli.SetupVersion(cmd, "rsk")
	setupCommands(cmd)
	return cmd
}

func rootPersistentPreRunE(cmd *cobra.Command, _ []string) error {
	noColor, err := cmd.Flags().GetBool("no-color")
	if err != nil {
		return err
	}
	ui.SetNoColor(noColor)

	if dir, dirErr := cmd.Flags().GetString("config"); dirErr != nil {
		return dirErr
	} else if dir != "" {
		config.SetConfigHome(dir)
	}

	quiet, err := cmd.Flags().GetBool("quiet")
	if err != nil {
		return err
	}
	ui.SetQuiet(quiet)

	verbose, err := cmd.Flags().GetBool("verbose")
	if err != nil {
		return err
	}
	ui.SetVerbose(verbose)
	ui.Debug(cmd.ErrOrStderr(), "config dir "+config.DefaultConfigFolderPath())

	return nil
}

// Execute runs the root command and exits with its code. A caught
// SIGINT/SIGTERM, or a prompt the user cancels (Ctrl+C or Esc), exits 130.
func Execute() {
	os.Exit(cli.Run(rootCmd, os.Args[1:], os.Stdout, os.Stderr,
		cli.WithSignals(), cli.WithClassifier(classifyAbort)))
}

// classifyAbort maps a canceled prompt to the interrupt the exit table knows.
func classifyAbort(err error) error {
	if errors.Is(err, ui.ErrAborted) {
		return cli.ErrInterrupted
	}
	return err
}
