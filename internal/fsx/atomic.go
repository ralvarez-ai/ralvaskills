// Package fsx provides filesystem helpers used throughout rsk.
package fsx

import (
	"io"
	"os"

	"go.ralva.dev/lib/fileio"

	"go.ralva.dev/ralvaskills/v3/internal/fsperm"
)

// WriteAtomic writes to a temporary file in the same directory as path, then
// renames the temporary file into place. The target is never partially written:
// readers always see either the previous file or the fully written new file.
//
// If path already exists, its permission bits are carried over to the new file.
// A nonexistent path gets fsperm.File.
//
// tempPattern is passed to os.CreateTemp; it must contain a "*" placeholder for
// the random suffix (e.g. ".rsk-*.tmp").
func WriteAtomic(path, tempPattern string, write func(io.Writer) error) error {
	return WriteAtomicPerm(path, tempPattern, fsperm.File, write)
}

// WriteAtomicPerm is WriteAtomic with an explicit mode for newly created files.
// Existing files keep their current mode regardless of newPerm.
func WriteAtomicPerm(path, tempPattern string, newPerm os.FileMode, write func(io.Writer) error) error {
	return fileio.WriteFileFunc(path, write, fileio.Options{
		Perm:             newPerm,
		TempPattern:      tempPattern,
		PreserveExisting: true,
	})
}
