# Stack Versions

> Versions are the baseline the examples were written against, not pins, and they may not be the latest: check and update them before relying on them. Use the latest release of each line - the project's `mise.toml`, `go.mod` or lockfile owns the exact version - and treat only the major as a compatibility boundary.

This skill pins **CLI-specific additions** beyond the core language stacks. Core CLI libraries (cobra, pflag, viper, typer) are canonical in the language-architect STACK files.

| Dependency | Version | Purpose |
|---|---|---|
| spf13/cobra | 1.10 | Go CLI framework - see [go-architect](../../languages/go-architect/STACK.md) |
| spf13/pflag | 1.0 | POSIX-style flags for cobra - see [go-architect](../../languages/go-architect/STACK.md) |
| spf13/viper | 1.21 | Layered config (flag/env/file/default precedence) - see [go-architect](../../languages/go-architect/STACK.md) |
| typer | 0.25 | Python CLI framework - see [python-architect](../../languages/python-architect/STACK.md) |
| charmbracelet/log | 1.0 | **Optional** Go - prettier human-facing structured logs alongside `slog` |
| charmbracelet/lipgloss | 1.1 | **Optional** Go - tables, boxes, padded layouts for `text` output mode |
| charmbracelet/bubbletea | 1.3 | **Optional** Go - full TUI when you need interactive screens (not a default) |
| rich | 15.0 | **Default** Python - color, tables, progress bars; TTY-aware |
| click | 8.4 | **Alternative** Python CLI framework - `typer` is built on it; use directly only for very low-level needs |

## Notes

- **TOML parsing:** stdlib `tomllib` (Python 3.11+) or `viper.SetConfigType("toml")` (Go). Format and locations: SKILL.md §4.
- **Config/XDG paths:** use `github.com/adrg/xdg` (Go) or `platformdirs` (Python) - don't hand-roll. Both default to OS-native paths on macOS (`~/Library/Application Support/<tool>/`) and Windows (`%APPDATA%`) when `XDG_*` env vars are unset; explicitly fall back to `~/.config/<tool>/` on macOS only if XDG dotfiles are intended (see SKILL.md §4).
- **Discovery order for config:** see SKILL.md §4. Wire via viper / typer-config.
- **Output formats:** every list/get subcommand supports `--output text|json|yaml` (`-o` short form); add `--output jsonl` for streaming large lists.
- **Color & TTY:** auto-detect TTY per stream (`stdout` vs `stderr`); respect non-empty `NO_COLOR` and `FORCE_COLOR` env vars; expose `--color=auto|always|never` flag to override env vars.
- **Distribution:** ship multi-arch static binaries (linux/macOS/windows × amd64/arm64) - `goreleaser` for Go, `uv tool install` for Python.

_Last reviewed: 2026-05-21_
_Skill version at last review: 1.0.0_
