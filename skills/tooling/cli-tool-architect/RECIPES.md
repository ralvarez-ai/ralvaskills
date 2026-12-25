# CLI Language Recipes

Implementation skeletons for the two canonical CLI stacks. See [SKILL.md](SKILL.md) for the language-agnostic conventions these implement.

## Exit-code reference

| Code | Meaning |
|---|---|
| `0` | Success |
| `1` | Generic / unspecified failure |
| `2` | Misuse - bad flag, missing required arg, invalid subcommand |
| `64`-`78` | sysexits.h categories - useful for shell scripts to dispatch on |
| `126` | Command found but not executable (rare for user CLIs) |
| `127` | Command not found |
| `130` | Interrupted by SIGINT (Ctrl-C) - exit 130 explicitly after cleanup if you trap SIGINT |
| custom | Domain-specific (`tool deploy` could return `10` for "deploy refused: dirty tree", `11` for "deploy refused: missing approval") |

- Document every non-standard exit code in `--help` or a dedicated `tool help exit-codes` page.
- Don't reuse codes across categories within one tool - once `10` means "dirty tree", it can't later mean something else.
- Misuse vs failure: parsing errors are 2; the tool worked but the operation failed is 1 or a custom non-zero.

## Output discipline - stdout/stderr separation

```bash
tool list --output json > items.json        # writes JSON data only to items.json
tool list --output json 2> tool.log         # writes logs only to tool.log
tool list --output json | jq -r '.[].name'  # pipes JSON array into jq; logs stay on stderr
```

- Data → stdout. The thing the user wants - JSON, the filename created, the resource ID, the table.
- Logs, progress, errors → stderr.
- Errors that prevent producing data exit non-zero.

## Output format flag examples

```
tool list                          # tabular text
tool list --output json            # machine-parseable
tool list --output jsonl          # streaming: one JSON object per line
tool list --output yaml            # machine-parseable, human-skimmable
tool get user 01J9... -o json      # short form
```

- `-o` short form is standard (`kubectl`, `gh`, `oc`).
- JSON output is stable and documented - clients depend on it. Schema changes are breaking.
- Don't pretty-print JSON by default. Emit valid JSON (array for lists, object for `get`) under `--output json`; add `--output jsonl` for streaming large lists so `tool list -o jsonl | grep` works.
- Use `--output yaml` for human eyeballing of complex nested data; rarely useful for pipes.

## Error message format

```
ERR  apply: deploy refused
     reason: dirty working tree (3 uncommitted files)
     hint:   commit or stash, then retry
```

Structured log example:

```
ERR  apply: deploy refused  reason="dirty working tree"  files=3  hint="commit or stash, then retry"
```

- No stack traces in user-facing errors. Log them at `debug` level (visible with `-vv`) or write to a file with a correlation id.
- Suggest the fix when the cause is unambiguous: `Did you mean: tool depoly → deploy?` (Levenshtein distance from known subcommands).
- Distinguish user errors from tool bugs. "Invalid flag value" → user error, exit 2. "Internal: nil pointer in handler" → bug, exit 1 with a "please file an issue at <repo>/issues" hint.

## Version output

```
tool 1.2.3 (rev abc1234, built 2026-05-21, go1.27.3)
```

Version + git short SHA + build date + runtime version. The SHA is critical for dev builds. `tool version --output json` for scripting.

## Go - cobra + pflag + viper

Canonical per [go-architect §11](../../languages/go-architect/SKILL.md#11-dependencies--logging).

```go
// cmd/root.go
package cmd

import (
    "errors"
    "fmt"
    "os"
    "path/filepath"
    "strings"

    "github.com/adrg/xdg"
    "github.com/spf13/cobra"
    "github.com/spf13/viper"
)

type exitError struct {
    err  error
    code int
}

func (e *exitError) Error() string { return e.err.Error() }
func (e *exitError) Unwrap() error { return e.err }

func newViper() (*viper.Viper, error) {
    v := viper.New()
    v.SetEnvPrefix("TOOL")
    v.SetEnvKeyReplacer(strings.NewReplacer("-", "_"))
    v.AutomaticEnv()
    v.SetConfigName("config")
    v.SetConfigType("toml")
    v.AddConfigPath(filepath.Join(xdg.ConfigHome, "tool"))

    if err := v.ReadInConfig(); err != nil {
        var notFound viper.ConfigFileNotFoundError
        if !errors.As(err, &notFound) {
            return nil, fmt.Errorf("read config: %w", err)
        }
    }
    return v, nil
}

func newRootCmd(v *viper.Viper) *cobra.Command {
    cmd := &cobra.Command{
        Use:           "tool",
        Short:         "Brief description of the tool.",
        SilenceUsage:  true,
        SilenceErrors: true,
    }
    cmd.SetFlagErrorFunc(func(_ *cobra.Command, err error) error {
        return &exitError{code: 2, err: err}
    })
    cmd.AddCommand(newListCmd(v))
    return cmd
}

func Execute() {
    v, err := newViper()
    if err != nil {
        fmt.Fprintln(os.Stderr, err)
        os.Exit(1)
    }
    if err := newRootCmd(v).Execute(); err != nil {
        fmt.Fprintln(os.Stderr, err)
        var ee *exitError
        if errors.As(err, &ee) {
            os.Exit(ee.code)
        }
        os.Exit(1)
    }
}

// cmd/list.go
package cmd

import (
    "github.com/spf13/cobra"
    "github.com/spf13/viper"
)

func newListCmd(v *viper.Viper) *cobra.Command {
    cmd := &cobra.Command{
        Use:     "list",
        Short:   "List resources.",
        Example: "  tool list --output json | jq -r '.[].name'",
        PreRunE: func(cmd *cobra.Command, _ []string) error {
            return v.BindPFlag("output", cmd.Flags().Lookup("output"))
        },
        RunE: func(cmd *cobra.Command, _ []string) error {
            return runList(cmd.Context(), v.GetString("output"))
        },
    }
    cmd.Flags().StringP("output", "o", "text", "Output format: text, json, jsonl, yaml")
    return cmd
}
```

- **Constructor-wired, no `init()` globals**: keeps Cobra/Viper clean under `gochecknoinits`, avoids global `BindPFlag` collisions across subcommands sharing `--output`, and keeps `SilenceUsage: true` so runtime errors don't dump help text.
- **Viper env and config loading**: `v.SetEnvPrefix("TOOL")`, `v.SetEnvKeyReplacer(strings.NewReplacer("-", "_"))`, `v.AutomaticEnv()`, and `v.AddConfigPath(filepath.Join(xdg.ConfigHome, "tool"))` (`xdg.ConfigHome` is a `string`, not a function). On macOS, `adrg/xdg` defaults to `~/Library/Application Support` when `XDG_CONFIG_HOME` is unset - see SKILL.md §4 if `~/.config/<tool>` is preferred.
- **Exit 2 for misuse**: `SetFlagErrorFunc` maps flag errors to `&exitError{code: 2, err: err}`; wrap positional `Args` validation errors the same way.
- **`charmbracelet/log`** for prettier human output when slog's default text handler feels too sparse - keeps structure, adds color and alignment.
- **`charmbracelet/lipgloss`** for tables, boxes, padded layouts in `text` output mode.
- **Completions:** `cobra` generates them - register a `completion` subcommand following the cobra docs.

## Python - typer (+ rich)

Canonical per [python-architect §10](../../languages/python-architect/SKILL.md#11-tooling).

```python
from dataclasses import asdict
import json

import typer
import yaml
from rich.console import Console

app = typer.Typer(help="Brief description of the tool.")
err = Console(stderr=True)


@app.command(name="list")
def list_items(
    output: str = typer.Option("text", "--output", "-o", help="text|json|jsonl|yaml"),
) -> None:
    """List resources."""
    items = fetch_items()  # sequence of dataclasses with .id and .name
    rows = [asdict(item) for item in items]
    if output == "json":
        typer.echo(json.dumps(rows))
    elif output == "jsonl":
        for row in rows:
            typer.echo(json.dumps(row))
    elif output == "yaml":
        typer.echo(yaml.safe_dump(rows, sort_keys=False), nl=False)
    elif output == "text":
        for item in items:
            typer.echo(f"{item.id}\t{item.name}")
    else:
        err.print(f"invalid --output value: {output!r} (expected text|json|jsonl|yaml)")
        raise typer.Exit(code=2)


if __name__ == "__main__":
    app()
```

- **`typer.echo`** for stdout; `Console(stderr=True)` (rich) for logs.
- **Config loading:** `tomllib` (stdlib, Python 3.11+) for reading; resolve config paths via `platformdirs` (OS-native defaults on macOS/Windows when `XDG_*` is unset; see SKILL.md §4 if `~/.config/<tool>` is intended on macOS).
- **`rich`** for tables, progress bars, color - auto-detects TTY, respects `NO_COLOR`, integrates with Python logging.
- **Completions:** `typer` generates them - `tool --install-completion`.
- **Distribution:** `uv tool install <package>` is the cleanest install path for Python CLIs in 2026; `pipx` is the legacy default.
