package git

import (
	"bytes"
	"context"
	"errors"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

// run executes git in dir, failing the test on error.
func run(ctx context.Context, t *testing.T, dir string, args ...string) {
	t.Helper()
	c := exec.CommandContext(ctx, "git", args...)
	c.Dir = dir
	// The user's own git config (commit signing, hooks, templates) must not leak
	// into a fixture: a test repository is never signed.
	c.Env = append(os.Environ(),
		"GIT_CONFIG_GLOBAL=/dev/null", "GIT_CONFIG_NOSYSTEM=1",
		"GIT_AUTHOR_NAME=test", "GIT_AUTHOR_EMAIL=test@example.com",
		"GIT_COMMITTER_NAME=test", "GIT_COMMITTER_EMAIL=test@example.com",
	)
	if out, err := c.CombinedOutput(); err != nil {
		t.Fatalf("git %v: %v\n%s", args, err, out)
	}
}

// commit writes a file and commits it in dir.
func commit(ctx context.Context, t *testing.T, dir, file, msg string) {
	t.Helper()
	if err := os.WriteFile(filepath.Join(dir, file), []byte(msg), 0o644); err != nil {
		t.Fatalf("write %s: %v", file, err)
	}
	run(ctx, t, dir, "add", file)
	run(ctx, t, dir, "commit", "-m", msg)
}

//nolint:paralleltest // subtests share and mutate cloneA/cloneB sequentially by design; see comment below
func TestBehind(t *testing.T) {
	ctx := t.Context()

	root := t.TempDir()
	remote := filepath.Join(root, "remote.git")
	cloneA := filepath.Join(root, "a") // the clone we call Behind() on
	cloneB := filepath.Join(root, "b") // pushes new commits so a falls behind

	run(ctx, t, root, "init", "--bare", remote)

	run(ctx, t, root, "clone", remote, cloneA)
	commit(ctx, t, cloneA, "seed.txt", "seed")
	run(ctx, t, cloneA, "push", "origin", "HEAD")

	run(ctx, t, root, "clone", remote, cloneB)

	// Subtests intentionally run sequentially, not in parallel: they share
	// and mutate cloneA/cloneB across steps (each depends on the git state
	// the previous one left behind), so t.Parallel() here would race on the
	// same .git directories.
	//nolint:paralleltest // sequential by design, see comment above
	t.Run("up to date", func(t *testing.T) {
		n, err := behind(ctx, cloneA, runner{allowFile: true})
		if err != nil {
			t.Fatalf("Behind: %v", err)
		}
		if n != 0 {
			t.Errorf("Behind(up-to-date clone) = %d, want 0", n)
		}
	})

	//nolint:paralleltest // sequential by design, see comment above
	t.Run("behind after remote gets new commits", func(t *testing.T) {
		commit(ctx, t, cloneB, "one.txt", "one")
		commit(ctx, t, cloneB, "two.txt", "two")
		run(ctx, t, cloneB, "push", "origin", "HEAD")

		n, err := behind(ctx, cloneA, runner{allowFile: true})
		if err != nil {
			t.Fatalf("Behind: %v", err)
		}
		if n != 2 {
			t.Errorf("Behind(clone 2 commits behind) = %d, want 2", n)
		}
	})

	//nolint:paralleltest // sequential by design, see comment above
	t.Run("no upstream tracking branch", func(t *testing.T) {
		noUpstream := filepath.Join(root, "no-upstream")
		run(ctx, t, root, "init", noUpstream)
		commit(ctx, t, noUpstream, "solo.txt", "solo")

		n, err := behind(ctx, noUpstream, runner{allowFile: true})
		if err != nil {
			t.Fatalf("Behind(no upstream): unexpected error: %v", err)
		}
		if n != 0 {
			t.Errorf("Behind(no upstream) = %d, want 0", n)
		}
	})
}

func TestPullHardenedRunner(t *testing.T) {
	t.Parallel()
	ctx := t.Context()

	root := t.TempDir()
	remote := filepath.Join(root, "remote.git")
	cloneA := filepath.Join(root, "a")
	cloneB := filepath.Join(root, "b")

	run(ctx, t, root, "init", "--bare", remote)
	run(ctx, t, root, "clone", remote, cloneA)
	commit(ctx, t, cloneA, "seed.txt", "seed")
	run(ctx, t, cloneA, "push", "origin", "HEAD")
	run(ctx, t, root, "clone", remote, cloneB)
	commit(ctx, t, cloneB, "next.txt", "next")
	run(ctx, t, cloneB, "push", "origin", "HEAD")

	var out bytes.Buffer
	if err := pull(ctx, cloneA, &out, runner{allowFile: true}); err != nil {
		t.Fatalf("pull: %v", err)
	}
	if !strings.Contains(out.String(), "next.txt") {
		t.Errorf("pull stdout = %q, want mention of next.txt", out.String())
	}

	// Production runner (allowFile: false) must reject local file remotes and
	// return a scrubbed *Error instead of dumping raw stderr.
	err := Pull(ctx, cloneA, nil)
	var gitErr *Error
	if !errors.As(err, &gitErr) {
		t.Fatalf("Pull error = %T (%v), want *Error", err, err)
	}
	if gitErr.Op != "pull" {
		t.Errorf("Error.Op = %q, want pull", gitErr.Op)
	}
}
