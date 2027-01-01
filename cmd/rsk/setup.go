package main

import (
	"strings"

	"github.com/spf13/cobra"

	"go.ralva.dev/lib/term"

	"go.ralva.dev/ralvaskills/v3/internal/cmdx"
	"go.ralva.dev/ralvaskills/v3/internal/tool"
	"go.ralva.dev/ralvaskills/v3/internal/ui"
)

// setupCommands registers all subcommands and their flags with the root command.
func setupCommands(root *cobra.Command) {
	root.AddGroup(rootGroups...)

	// Cobra's built-in help/completion commands would otherwise land in an
	// untitled block; devtrack and finance file theirs under a group too.
	root.SetHelpCommandGroupID(groupOther)
	root.SetCompletionCommandGroupID(groupOther)

	registerCatalogCommands(root)
	registerToolsAndSources(root)
	registerLifecycleCommands(root)
	registerInstallCommands(root)
	registerViewCommands(root)
	registerStateCommands(root)
	registerRowActions()

	markDestructive()
	assignGroups()
}

// registerCatalogCommands registers the catalog tree and its flags.
func registerCatalogCommands(root *cobra.Command) {
	// catalog command tree: catalog (all skills), catalog bundles, and
	// catalog bundle <name>. The bundles view used to hide behind a bare
	// --bundle; it is its own subcommand now.
	root.AddCommand(catalogCmd)
	term.MarkTableView(catalogCmd)
	f := catalogCmd.Flags()
	cmdx.RegisterInclude(catalogCmd, "Include extra skills in the output", cmdx.IncludePersonal, cmdx.IncludePrivate)
	f.String(cmdx.FlagSource, "", "Filter by source: local|official|git")
	registerSourceCompletion(catalogCmd)
	addOutputFlag(catalogCmd)

	catalogCmd.AddCommand(catalogBundlesCmd)
	term.MarkTableView(catalogBundlesCmd)
	addOutputFlag(catalogBundlesCmd)

	catalogCmd.AddCommand(catalogBundleCmd)
	term.MarkTableView(catalogBundleCmd)
	f = catalogBundleCmd.Flags()
	cmdx.RegisterInclude(
		catalogBundleCmd,
		"Include extra skills in the output",
		cmdx.IncludePersonal,
		cmdx.IncludePrivate,
	)
	f.String(cmdx.FlagSource, "", "Filter by source: local|official|git")
	registerSourceCompletion(catalogBundleCmd)
	addOutputFlag(catalogBundleCmd)
}

// registerToolsAndSources registers the tools, source and resolve commands.
func registerToolsAndSources(root *cobra.Command) {
	// tools command (canonical) and the hidden legacy `claude tools` path,
	// both built by the same factory.
	root.AddCommand(canonicalTools.root)
	term.MarkTableView(canonicalTools.list)

	registerSourceCommands(root)
	registerResolveCommand(root)
}

// registerLifecycleCommands registers destroy and init.
func registerLifecycleCommands(root *cobra.Command) {
	// destroy command
	root.AddCommand(destroyCmd)
	destroyCmd.Flags().BoolP(cmdx.FlagYes, "y", false, "Skip the confirmation prompt")

	// init command
	root.AddCommand(initCmd)
	f := initCmd.Flags()
	f.Bool(cmdx.FlagForce, false, "Overwrite the existing machine config if present")
}

// registerInstallCommands registers install and the commands that share its flags.
func registerInstallCommands(root *cobra.Command) {
	// install command
	root.AddCommand(installCmd)
	f := installCmd.Flags()
	f.Bool(cmdx.FlagGlobal, false, "Install to the configured global skills dir(s)")
	f.String(cmdx.FlagFor, "", forFlagUsage("With --global, scope to a single tool: "))
	cmdx.RegisterInclude(installCmd, "Allow installing extra skills", cmdx.IncludePersonal)
	f.Bool(cmdx.FlagPin, false, "Also pin installed skills in the project (project scope only)")
	f.String(cmdx.FlagVersion, "", "Pin to a specific repo tag (local skills only)")
	f.Bool(cmdx.FlagDryRun, false, "Show what would be installed without doing it")
	f.BoolP(cmdx.FlagYes, "y", false, "Skip the confirmation prompt")
	f.Bool(cmdx.FlagApplyPermissions, false, "Write the tool permissions the skills declare without asking")
	f.Bool(cmdx.FlagSkipPermissions, false, "Report the declared tool permissions and write none")
	f.StringSlice(
		flagTrust,
		nil,
		"Approve an unregistered @owner/repo source for this run only (for CI; --yes never does)",
	)
	f.Bool(
		flagShared,
		false,
		"Write a private source's skills to the committed rsk files (for a project that is itself private)",
	)
	f.String(
		flagFrom,
		"",
		"Install the one skill in this directory as a one-off: nothing is recorded, nothing can restore it",
	)
	f.Bool(
		flagSave,
		false,
		"Register the unregistered source this install used, untrusted (trust it with 'rsk source trust')",
	)
	registerForCompletion(installCmd, false)

	root.AddCommand(syncCmd)
	syncCmd.Flags().Bool(flagMCP, false, "Also register the rsk MCP server")
	syncCmd.Flags().Bool(cmdx.FlagDryRun, false, "Preview changes without applying them")
	syncCmd.Flags().BoolP(cmdx.FlagYes, "y", false, "Skip the confirmation prompt")
	syncCmd.Flags().
		StringSlice(flagTrust, nil, "Approve a source the lock names but this machine has not declared, for this run only")
}

// registerViewCommands registers list, new and pin.
func registerViewCommands(root *cobra.Command) {
	// list command
	root.AddCommand(listCmd)
	term.MarkTableView(listCmd)
	f := listCmd.Flags()
	f.Bool(cmdx.FlagGlobal, false, "List global skills")
	f.String(cmdx.FlagFor, "", forFlagUsage("Scope --global to a single tool: "))
	cmdx.RegisterInclude(listCmd, "Include extra skills in the output", cmdx.IncludePersonal)
	addOutputFlag(listCmd)
	registerForCompletion(listCmd, false)

	// new command
	root.AddCommand(newCmd)
	f = newCmd.Flags()
	f.String(cmdx.FlagFor, "", forFlagUsage("Tools to configure: "))
	f.Bool(flagMCP, false, "Register the rsk MCP server in the project's client config")
	f.Bool(flagGuide, false, "Install and pin the rsk-guide skill")
	registerForCompletion(newCmd, true)

	// pin and unpin commands
	root.AddCommand(pinCmd)
	pinCmd.Flags().Bool(cmdx.FlagRemove, false, "Unpin the skill instead of pinning it")
	pinCmd.Flags().Bool(flagShared, false, "Move a private source's skill into the committed rsk files, on purpose")
	pinCmd.Flags().BoolP(cmdx.FlagYes, "y", false, "Accept the digest of a remote skill after showing it")
}

// registerStateCommands registers status, uninstall, update and mcp.
func registerStateCommands(root *cobra.Command) {
	// status command
	root.AddCommand(statusCmd)
	term.MarkTableView(statusCmd)
	f := statusCmd.Flags()
	f.Bool(cmdx.FlagGlobal, false, "Show global skills only")
	f.String(cmdx.FlagFor, "", forFlagUsage("Scope --global to a single tool: "))
	f.Bool("project", false, "Show project skills only")
	f.Bool(cmdx.FlagStack, false, "Fetch latest versions and show STACK.md drift (network, opt-in)")
	f.Bool(cmdx.FlagRefresh, false, "With --stack: bypass the 24h cache and force a re-fetch")
	cmdx.RegisterInclude(statusCmd, "Include extra skills in the output", cmdx.IncludePersonal)
	addOutputFlag(statusCmd)
	registerForCompletion(statusCmd, false)

	// uninstall command
	root.AddCommand(uninstallCmd)
	f = uninstallCmd.Flags()
	f.Bool(cmdx.FlagGlobal, false, "Uninstall from the configured global skills dir(s)")
	f.String(cmdx.FlagFor, "", forFlagUsage("With --global, scope to a single tool: "))
	cmdx.RegisterInclude(uninstallCmd, "Allow uninstalling extra skills", cmdx.IncludePersonal)
	f.Bool(cmdx.FlagDryRun, false, "Show what would be uninstalled without doing it")
	f.BoolP(cmdx.FlagYes, "y", false, "Skip the confirmation prompt")
	registerForCompletion(uninstallCmd, false)

	// update command
	root.AddCommand(updateCmd)
	f = updateCmd.Flags()
	f.Bool(cmdx.FlagGlobal, false, "Update global skills")
	f.String(cmdx.FlagFor, "", forFlagUsage("Scope --global to a single tool: "))
	cmdx.RegisterInclude(
		updateCmd,
		"Also update extra skills; official also syncs the official skill cache",
		cmdx.IncludePersonal,
		cmdx.IncludeOfficial,
	)
	f.Bool(cmdx.FlagDryRun, false, "Show what would be updated without doing it")
	f.BoolP(cmdx.FlagYes, "y", false, "Skip the confirmation prompt")
	f.Bool(cmdx.FlagApplyPermissions, false, "Write newly declared tool permissions without asking")
	f.Bool(cmdx.FlagSkipPermissions, false, "Report newly declared tool permissions and write none")
	f.Bool(cmdx.FlagRevokeRemoved, false, "Withdraw the permissions a newer version no longer declares")
	registerForCompletion(updateCmd, false)

	// mcp command
	root.AddCommand(mcpCmd)
	mcpCmd.Flags().Bool("read-only", false, "Expose only read-only MCP tools")
}

// registerRowActions binds the TUI row actions of the table views.
func registerRowActions() {
	// row actions: install/uninstall directly from a catalog/list table row
	// in the TUI, instead of leaving the view to type the name.
	ui.MarkRowAction(catalogCmd, "i", "install", installCmd)
	ui.MarkRowAction(catalogBundlesCmd, "i", "install", installCmd)
	ui.MarkRowAction(catalogBundleCmd, "i", "install", installCmd)
	ui.MarkRowAction(listCmd, "u", "uninstall", uninstallCmd)
	ui.MarkRowAction(listCmd, "p", "pin", pinCmd)
	ui.MarkRowActionArgs(listCmd, "n", "unpin", pinCmd, func(id string, _ term.Data) []string {
		return []string{id, "--" + cmdx.FlagRemove}
	})

	// row actions for the Claude tools view: allow, deny, or remove the tool
	// under the cursor without leaving the table to type its rule.
	for _, t := range []toolsCmds{canonicalTools} {
		ui.MarkRowAction(t.list, "a", "allow", t.allow)
		ui.MarkRowAction(t.list, "d", "deny", t.deny)
		ui.MarkRowAction(t.list, "x", "remove", t.remove)
	}

	// status renders one table per scanned directory, so its uninstall action
	// resolves --global/--for from the table the row came from.
	ui.MarkRowActionScoped(statusCmd, "u", "uninstall", uninstallCmd, statusRowActionScope)
}

// markDestructive flags the commands that change or delete files, so the
// interactive session asks before running them (unless --yes is given).
func markDestructive() {
	for _, cmd := range []*cobra.Command{destroyCmd, installCmd, uninstallCmd, updateCmd, syncCmd} {
		term.MarkDestructive(cmd)
	}
}

// assignGroups files each top-level command under its help section.
func assignGroups() {
	for id, cmds := range map[string][]*cobra.Command{
		groupMachine:   {initCmd},
		groupProject:   {newCmd, destroyCmd},
		groupInstall:   {installCmd, uninstallCmd, updateCmd, syncCmd},
		groupPinning:   {pinCmd},
		groupToolsConf: {canonicalTools.root},
		groupViews:     {listCmd, catalogCmd, statusCmd, resolveCmd},
		groupOther:     {mcpCmd},
	} {
		for _, cmd := range cmds {
			cmd.GroupID = id
		}
	}
}

// forFlagUsage builds the --for help from the tool registry, so registering an
// adapter lists it in every command without editing each flag.
func forFlagUsage(lead string) string {
	return lead + strings.Join(tool.Names(), "|") + "|" + cmdx.ForAll
}
