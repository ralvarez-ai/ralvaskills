package permission

import (
	"reflect"
	"testing"

	"go.ralva.dev/ralvaskills/v3/internal/manifest"
)

func TestReconcileProjectWarnsOnMissingMod(t *testing.T) {
	t.Parallel()

	var warned []string
	lock := manifest.Lock{}
	got, result := ReconcileProject(lock, ProjectOptions{
		RskDir: t.TempDir(),
		Warn:   func(msg string) { warned = append(warned, msg) },
	})
	if len(warned) != 1 {
		t.Fatalf("warnings = %v, want one", warned)
	}
	if !result.Empty() {
		t.Errorf("result = %+v, want empty", result)
	}
	if !reflect.DeepEqual(got, lock) {
		t.Errorf("lock = %+v, want it unchanged", got)
	}
}

func TestReconcileProjectWithoutWarnDoesNotPanic(t *testing.T) {
	t.Parallel()

	lock := manifest.Lock{}
	got, _ := ReconcileProject(lock, ProjectOptions{RskDir: t.TempDir()})
	if !reflect.DeepEqual(got, lock) {
		t.Errorf("lock = %+v, want it unchanged", got)
	}
}
