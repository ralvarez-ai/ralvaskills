package project

import (
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"slices"

	"go.ralva.dev/ralvaskills/v3/internal/tool"
)

// fileSnapshot records a config file before rsk mutates it, so a failure after
// preflight can restore every client's configuration instead of leaving a
// partial registration behind.
type fileSnapshot struct {
	path       string
	existed    bool
	data       []byte
	mode       os.FileMode
	dirExisted bool
}

func snapshotFile(path string) (fileSnapshot, error) {
	s := fileSnapshot{path: path}
	info, err := os.Stat(path)
	switch {
	case err == nil:
		s.existed = true
		s.mode = info.Mode().Perm()
		if s.data, err = os.ReadFile(path); err != nil {
			return s, fmt.Errorf("read %s: %w", path, err)
		}
	case errors.Is(err, os.ErrNotExist):
	default:
		return s, err
	}
	dir := filepath.Dir(path)
	if _, dirErr := os.Stat(dir); dirErr == nil {
		s.dirExisted = true
	} else if !errors.Is(dirErr, os.ErrNotExist) {
		return s, dirErr
	}
	return s, nil
}

// snapshotMCPConfigs captures every selected client's config and, when Claude
// Code is selected, its workflow pointer before registration writes anything.
func snapshotMCPConfigs(projectDir string, tools []tool.ID) ([]fileSnapshot, error) {
	var snapshots []fileSnapshot
	seen := make(map[string]bool)
	add := func(path string) error {
		if seen[path] {
			return nil
		}
		seen[path] = true
		snap, err := snapshotFile(path)
		if err != nil {
			return err
		}
		snapshots = append(snapshots, snap)
		return nil
	}
	for _, id := range tools {
		if _, ok := tool.Get(id); !ok {
			continue
		}
		path, err := tool.MCPConfigPath(projectDir, id)
		if err != nil {
			return nil, err
		}
		if err = add(path); err != nil {
			return nil, err
		}
	}
	if slices.Contains(tools, tool.ClaudeID) {
		if err := add(filepath.Join(projectDir, tool.ClaudeFileName)); err != nil {
			return nil, err
		}
	}
	return snapshots, nil
}

// restore puts every snapshotted file back to its pre-registration state.
func restore(snapshots []fileSnapshot) error {
	var errs []error
	for _, s := range slices.Backward(snapshots) {
		if s.existed {
			if err := os.WriteFile(s.path, s.data, s.mode); err != nil {
				errs = append(errs, fmt.Errorf("restore %s: %w", s.path, err))
			}
			continue
		}
		if err := os.Remove(s.path); err != nil && !errors.Is(err, os.ErrNotExist) {
			errs = append(errs, fmt.Errorf("remove %s: %w", s.path, err))
		}
		if !s.dirExisted {
			_ = os.Remove(filepath.Dir(s.path))
		}
	}
	return errors.Join(errs...)
}
