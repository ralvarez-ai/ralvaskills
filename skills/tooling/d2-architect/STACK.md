# Stack Versions

| Dependency | Pinned version |
|---|---|
| d2 | 0.12.1 (module github.com/d2lang/d2) |
| go | 1.27 |
| mermaid (npm; only needed for local mmdc exports) | 13.0 |
| @mermaid-js/mermaid-cli | 12.2 |

_Notes: the `oss.terrastruct.com/d2` Go module is a stale mirror stuck at v0.7.1; always
install `github.com/d2lang/d2@latest`. GitHub renders Mermaid with its own bundled
version, so local mermaid pins only matter for `mmdc` exports, never for GitHub rendering._

_Last reviewed: 2026-12-27_
_Skill version at last review: 1.0.0_
