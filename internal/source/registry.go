package source

import (
	"archive/tar"
	"compress/gzip"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strings"
	"time"

	"go.ralva.dev/ralvaskills/v3/internal/fsperm"
	"go.ralva.dev/ralvaskills/v3/internal/skill"
)

const (
	// DefaultHTTPTimeout is the timeout applied to all HTTP requests made to
	// the hosted registry.
	DefaultHTTPTimeout = 30 * time.Second

	// IndexFileName is the filename of the registry skill index.
	IndexFileName = "index.json"

	// TarballOpenFlags are the open flags used when writing extracted tarball
	// entries to disk.
	TarballOpenFlags = os.O_CREATE | os.O_WRONLY | os.O_TRUNC

	// DefaultMaxTotalBytes bounds total unpacked bytes accepted from a tarball.
	DefaultMaxTotalBytes = 32 << 20
	// DefaultMaxFileBytes bounds bytes accepted for a single unpacked file.
	DefaultMaxFileBytes = 8 << 20
	// DefaultMaxFiles bounds the number of entries accepted from a tarball.
	DefaultMaxFiles = 2000
)

type tarLimits struct {
	maxTotalBytes int64
	maxFileBytes  int64
	maxFiles      int
}

func defaultTarLimits() tarLimits {
	return tarLimits{
		maxTotalBytes: DefaultMaxTotalBytes,
		maxFileBytes:  DefaultMaxFileBytes,
		maxFiles:      DefaultMaxFiles,
	}
}

type (
	// IndexEntry mirrors the SkillEntry shape in the published index.json.
	IndexEntry struct {
		Name        string                   `json:"name"`
		Description string                   `json:"description"`
		Personal    bool                     `json:"personal"`
		Deprecated  bool                     `json:"deprecated"`
		Latest      string                   `json:"latest"`
		Versions    map[string]*IndexVersion `json:"versions"`
	}

	// IndexVersion is one published version of a skill within IndexEntry.
	IndexVersion struct {
		Version    string `json:"version"`
		ArchiveURL string `json:"archive_url"`
	}

	// Index is the published registry index: the skill table plus the retired
	// names that still resolve to the skill which replaced them.
	Index struct {
		Skills  map[string]*IndexEntry
		Aliases map[string]string
	}

	registryIndex struct {
		Aliases map[string]string      `json:"aliases"`
		Skills  map[string]*IndexEntry `json:"skills"`
	}

	// Registry resolves skills from the hosted registry at baseURL.
	// Downloaded tarballs are extracted and cached in cacheDir.
	Registry struct {
		spec     Spec
		baseURL  string
		cacheDir string
		client   *http.Client
	}
)

// newRegistry returns a Registry backed by spec.URL, caching extractions in
// cacheDir.
func newRegistry(spec Spec, cacheDir string) *Registry {
	return &Registry{
		spec:     spec,
		baseURL:  spec.URL,
		cacheDir: cacheDir,
		client:   &http.Client{Timeout: DefaultHTTPTimeout},
	}
}

// Spec returns the descriptor the source was built from.
func (r *Registry) Spec() Spec {
	return r.spec
}

// Index fetches and returns the registry index.
func (r *Registry) Index(ctx context.Context) (Index, error) {
	url := r.baseURL + "/" + IndexFileName
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, http.NoBody)
	if err != nil {
		return Index{}, fmt.Errorf("build index request: %w", err)
	}

	var resp *http.Response
	resp, err = r.client.Do(req)
	if err != nil {
		return Index{}, fmt.Errorf("fetch index: %w", err)
	}
	defer func() { _ = resp.Body.Close() }()

	if resp.StatusCode != http.StatusOK {
		return Index{}, fmt.Errorf("fetch index: HTTP %d from %s", resp.StatusCode, url)
	}

	var idx registryIndex
	if err = json.NewDecoder(resp.Body).Decode(&idx); err != nil {
		return Index{}, fmt.Errorf("decode index: %w", err)
	}
	return Index{Skills: idx.Skills, Aliases: idx.Aliases}, nil
}

// ResolveAlias maps a retired skill name to the name that replaced it. A name
// that is not retired is returned unchanged.
func ResolveAlias(name string, aliases map[string]string) string {
	if next, ok := aliases[name]; ok {
		return next
	}
	return name
}

// All fetches the index and returns every skill at its latest version.
func (r *Registry) All(ctx context.Context) ([]skill.Skill, error) {
	idx, err := r.Index(ctx)
	if err != nil {
		return nil, err
	}

	skills := make([]skill.Skill, 0, len(idx.Skills))
	for _, entry := range idx.Skills {
		if entry.Deprecated {
			continue
		}
		skills = append(skills, skill.Skill{
			Name:        entry.Name,
			Version:     entry.Latest,
			Description: entry.Description,
			Source:      skill.SourceRegistry,
			IsPersonal:  entry.Personal,
		})
	}
	return skills, nil
}

// Find returns the skill at its latest version, downloading and caching the
// tarball if not already present in cacheDir.
func (r *Registry) Find(ctx context.Context, name string) (skill.Skill, error) {
	return r.FindVersion(ctx, name, "")
}

// FindVersion returns the skill at a specific version. An empty version string
// selects the latest version. A retired name resolves to the skill that
// replaced it, and the returned skill carries the new name.
func (r *Registry) FindVersion(ctx context.Context, name, version string) (skill.Skill, error) {
	idx, err := r.Index(ctx)
	if err != nil {
		return skill.Skill{}, err
	}

	name = ResolveAlias(name, idx.Aliases)
	entry, ok := idx.Skills[name]
	if !ok {
		return skill.Skill{}, fmt.Errorf("%w: registry skill %q not found", ErrNotFound, name)
	}
	if version == "" {
		version = entry.Latest
	}

	ver, ok := entry.Versions[version]
	if !ok {
		return skill.Skill{}, fmt.Errorf("%w: registry skill %q has no version %s", ErrNotFound, name, version)
	}

	skillDir, err := r.ensureCached(ctx, name, version, ver.ArchiveURL)
	if err != nil {
		return skill.Skill{}, fmt.Errorf("cache skill %q@%s: %w", name, version, err)
	}

	return skill.Skill{
		Name:        name,
		Version:     version,
		Description: entry.Description,
		Path:        skillDir,
		Source:      skill.SourceRegistry,
		IsPersonal:  entry.Personal,
	}, nil
}

// ensureCached downloads and extracts the tarball for name@version if not
// already present in cacheDir. Returns the path to the extracted skill
// directory.
//
// A cache entry counts as present only if it contains SKILL.md. An empty or
// partial directory — e.g. left behind by an interrupted earlier download — is
// treated as a miss and re-fetched, so a stale dir can never permanently shadow
// the real content. Extraction goes to a sibling temp dir that is atomically
// renamed into place, so an interrupted run never leaves a partial cache entry.
func (r *Registry) ensureCached(ctx context.Context, name, version, archiveURL string) (string, error) {
	skillDir := filepath.Join(r.cacheDir, name, version)
	if cacheComplete(skillDir) {
		return skillDir, nil
	}
	// Clear any stale/partial entry before re-downloading.
	if err := os.RemoveAll(skillDir); err != nil {
		return "", fmt.Errorf("clear stale cache %s: %w", skillDir, err)
	}

	req, err := http.NewRequestWithContext(ctx, http.MethodGet, archiveURL, http.NoBody)
	if err != nil {
		return "", fmt.Errorf("build download request: %w", err)
	}

	var resp *http.Response
	resp, err = r.client.Do(req)
	if err != nil {
		return "", fmt.Errorf("download %s: %w", archiveURL, err)
	}
	defer func() { _ = resp.Body.Close() }()

	if resp.StatusCode != http.StatusOK {
		return "", fmt.Errorf("download %s: HTTP %d", archiveURL, resp.StatusCode)
	}

	if err = os.MkdirAll(filepath.Dir(skillDir), fsperm.Dir); err != nil {
		return "", fmt.Errorf("create cache dir: %w", err)
	}

	tmpDir, err := os.MkdirTemp(filepath.Dir(skillDir), "."+version+".tmp-")
	if err != nil {
		return "", fmt.Errorf("create temp cache dir: %w", err)
	}
	defer func() { _ = os.RemoveAll(tmpDir) }()

	if err = extractTarball(resp.Body, tmpDir, name); err != nil {
		return "", fmt.Errorf("extract tarball: %w", err)
	}
	if !cacheComplete(tmpDir) {
		return "", fmt.Errorf("downloaded archive for %s@%s has no %s", name, version, skill.SkillFileName)
	}

	if err = os.Rename(tmpDir, skillDir); err != nil {
		return "", fmt.Errorf("finalize cache %s: %w", skillDir, err)
	}

	return skillDir, nil
}

// cacheComplete reports whether dir holds a fully extracted skill, identified
// by the presence of its SKILL.md manifest.
func cacheComplete(dir string) bool {
	_, err := os.Stat(filepath.Join(dir, skill.SkillFileName))
	return err == nil
}

// extractTarball extracts a .tar.gz stream into destDir. Archive entries
// rooted at skillName/ have that prefix stripped so files land directly in
// destDir.
//
// Only regular files and directories are accepted; symlinks, hard links, and
// other entry types are rejected to prevent escape attacks. All resolved paths
// are validated to remain inside destDir (zip-slip protection).
func extractTarball(r io.Reader, destDir, skillName string) error {
	return extractTarballWithLimits(r, destDir, skillName, defaultTarLimits())
}

func extractTarballWithLimits(r io.Reader, destDir, skillName string, lim tarLimits) error {
	gr, err := gzip.NewReader(r)
	if err != nil {
		return err
	}
	defer func() { _ = gr.Close() }()

	destDir = filepath.Clean(destDir)
	safeRoot := destDir + string(filepath.Separator)

	prefix := skillName + "/"
	tr := tar.NewReader(gr)
	var (
		totalBytes int64
		fileCount  int
	)
	for {
		hdr, nextErr := tr.Next()
		if nextErr == io.EOF {
			break
		}
		if nextErr != nil {
			return nextErr
		}
		written, count, entryErr := extractTarEntry(tr, hdr, prefix, destDir, safeRoot, lim, totalBytes, fileCount)
		if entryErr != nil {
			return entryErr
		}
		totalBytes += written
		fileCount = count
	}
	return nil
}

func extractTarEntry(
	tr *tar.Reader,
	hdr *tar.Header,
	prefix, destDir, safeRoot string,
	lim tarLimits,
	totalBytes int64,
	fileCount int,
) (written int64, nextCount int, err error) {
	switch hdr.Typeflag {
	case tar.TypeDir, tar.TypeReg:
	default:
		return 0, fileCount, fmt.Errorf("unsupported tar entry type %d for %q", hdr.Typeflag, hdr.Name)
	}

	target, skip, targetErr := tarEntryTarget(hdr.Name, prefix, destDir, safeRoot)
	if targetErr != nil || skip {
		return 0, fileCount, targetErr
	}

	if hdr.Typeflag == tar.TypeDir {
		return 0, fileCount, os.MkdirAll(target, fsperm.Dir)
	}

	fileCount++
	if fileCount > lim.maxFiles {
		return 0, fileCount, fmt.Errorf("archive exceeds maximum file count (%d)", lim.maxFiles)
	}
	remaining := lim.maxTotalBytes - totalBytes
	if hdr.Size < 0 || hdr.Size > lim.maxFileBytes || hdr.Size > remaining {
		return 0, fileCount, fmt.Errorf("archive entry %q exceeds size limits", hdr.Name)
	}
	capBytes := min(lim.maxFileBytes, remaining)
	mode := os.FileMode(uint32(hdr.Mode & fsperm.Mask))
	written, fileErr := extractTarFile(tr, target, mode, capBytes)
	return written, fileCount, fileErr
}

// tarEntryTarget resolves a tar entry's name to a path under destDir,
// stripping the archive's skillName/ prefix. skip is true for an entry that
// resolves to destDir itself (the root dir entry, nothing to create). An
// entry that would resolve outside destDir is rejected (zip-slip
// protection).
func tarEntryTarget(name, prefix, destDir, safeRoot string) (target string, skip bool, err error) {
	rel := name
	if len(rel) > len(prefix) && rel[:len(prefix)] == prefix {
		rel = rel[len(prefix):]
	}
	if rel == "" || rel == "." {
		return "", true, nil
	}

	target = filepath.Join(destDir, filepath.FromSlash(rel))
	if target != destDir && !strings.HasPrefix(target, safeRoot) {
		return "", false, fmt.Errorf("archive entry %q escapes destination directory", name)
	}
	return target, false, nil
}

// extractTarFile writes one regular-file tar entry's contents to target,
// creating its parent directory first, and fails if the stream yields more
// than maxBytes.
func extractTarFile(tr *tar.Reader, target string, mode os.FileMode, maxBytes int64) (int64, error) {
	if err := os.MkdirAll(filepath.Dir(target), fsperm.Dir); err != nil {
		return 0, err
	}

	f, err := os.OpenFile(target, TarballOpenFlags, mode&fsperm.Mask)
	if err != nil {
		return 0, err
	}

	written, copyErr := io.Copy(f, io.LimitReader(tr, maxBytes+1))
	closeErr := f.Close()
	if copyErr != nil {
		return written, copyErr
	}
	if written > maxBytes {
		_ = os.Remove(target)
		return written, fmt.Errorf("archive entry %q exceeds size limit (%d bytes)", target, maxBytes)
	}
	return written, closeErr
}
