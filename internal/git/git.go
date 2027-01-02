// Package git provides thin wrappers around the git CLI for rsk operations.
package git

import (
	"context"
	"fmt"
	"io"
	"strconv"
	"strings"
)

// Pull runs "git pull" in dir using the hardened runner, streaming stdout to
// out while capturing, capping, and scrubbing stderr errors.
func Pull(ctx context.Context, dir string, out io.Writer) error {
	return pull(ctx, dir, out, runner{})
}

func pull(ctx context.Context, dir string, out io.Writer, r runner) error {
	return r.stream(ctx, dir, "pull", []string{"pull"}, func(rd io.Reader) error {
		dst := out
		if dst == nil {
			dst = io.Discard
		}
		_, err := io.Copy(dst, rd)
		return err
	})
}

// Behind fetches dir's remote and reports how many commits HEAD is behind its
// upstream tracking branch. Not every clone has a remote configured, or a
// branch tracking one (a bare `git init`, a detached HEAD, a fetch that fails
// because there's no network) — any of those make "how far behind" simply
// unmeasurable, so they report 0, nil rather than erroring. This is meant for
// a passive, best-effort drift check: a false "nothing to report" is far
// preferable to surfacing a spurious error.
func Behind(ctx context.Context, dir string) (int, error) {
	return behind(ctx, dir, runner{})
}

func behind(ctx context.Context, dir string, r runner) (int, error) {
	if _, err := r.run(ctx, dir, "fetch", "fetch", "--quiet"); err != nil {
		return 0, nil //nolint:nilerr // no remote/network — unmeasurable, not an error; see doc comment above
	}

	out, err := r.run(ctx, dir, "rev-list", "rev-list", "--count", "HEAD..@{u}")
	if err != nil {
		return 0, nil //nolint:nilerr // no upstream tracking branch — unmeasurable, not an error; see doc comment above
	}

	n, err := strconv.Atoi(strings.TrimSpace(string(out)))
	if err != nil {
		return 0, fmt.Errorf("parse rev-list count %q: %w", out, err)
	}
	return n, nil
}
