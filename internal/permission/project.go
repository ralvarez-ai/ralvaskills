package permission

import (
	"fmt"
	"path/filepath"

	"go.ralva.dev/ralvaskills/v3/internal/manifest"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

// ProjectOptions is one project reconciliation: the skills being installed and
// the policy the command gathered (flags, terminal, confirmation).
type ProjectOptions struct {
	// RskDir is the project's .rsk directory; its parent is the project root.
	RskDir string
	// Skills are the skills whose declarations are being installed.
	Skills []skill.Skill
	// Mode decides whether permissions are written.
	Mode Mode
	// RevokeRemoved also withdraws rules no longer declared.
	RevokeRemoved bool
	// Confirm asks the user; nil behaves like a decline.
	Confirm func(summary string) bool
	// Warn receives a read failure. A permission is best effort, so the
	// reconciliation reports and continues instead of failing the install.
	Warn func(msg string)
}

// ReconcileProject reconciles a project's declared tools with the lock's
// permissions. It reads the manifest itself so a caller without cobra can run
// it, and returns the lock unchanged on a read or reconcile error.
func ReconcileProject(lock manifest.Lock, opts ProjectOptions) (manifest.Lock, Result) {
	warn := opts.Warn
	if warn == nil {
		warn = func(string) {}
	}
	m, err := manifest.ReadMod(opts.RskDir)
	if err != nil {
		warn(fmt.Sprintf("tool permissions: %v", err))

		return lock, Result{}
	}
	next, result, err := Reconcile(lock, Options{
		ProjectRoot:   filepath.Dir(opts.RskDir),
		Tools:         m.Tools,
		Skills:        opts.Skills,
		Mode:          opts.Mode,
		RevokeRemoved: opts.RevokeRemoved,
		Confirm:       opts.Confirm,
	})
	if err != nil {
		warn(fmt.Sprintf("tool permissions: %v", err))

		return lock, Result{}
	}

	return next, result
}
