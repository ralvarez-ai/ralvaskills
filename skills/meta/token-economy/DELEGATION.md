# Token Economy - Delegating to Subagents

Reading and doing delegation tables, model/effort choices, and verification rules for [SKILL.md §4](SKILL.md#4-delegating-to-subagents).

A subagent works in its own context and returns only a summary. It is not free: it starts with its own system prompt and tool schemas, so a lookup of 1-3 tool calls is cheaper inline. **Use fresh subagents with a brief, never forks of a deep context** ([SKILL.md §7](SKILL.md#7-cache-and-context-hygiene)).

## Reading

| Task | Model | Effort | Ask it to return |
|---|---|---|---|
| Locate (where is X, which files) | haiku | low | paths + one line each |
| Understand (how does X flow) | haiku or sonnet | medium | <=300 words with `file:line` |
| Sweep / review many files | sonnet | medium | findings list, ranked |
| Design call, hard bug | opus | high | a recommendation, not a survey |

- **Brief it like a peer:** goal, what is ruled out, where to look, output shape, word cap.
- **Reports come back in caveman style.** Only a model reads them; fragments with exact paths, symbols and `file:line` refs lose nothing. Never for commits, docs or code, and not for user replies unless the user asked for caveman mode.
- **Fan out only for independent questions**, in one turn; don't redo the agent's work.
- **Claude Code:** built-in Explore runs on the *main* model; a user agent named `Explore` with `model: haiku` overrides it ([RECIPES §2](RECIPES.md#2-claude-code-agents)).
- **OpenCode:** subagents are `agents` entries with `mode: subagent`; effort is a model variant (`provider/model#high`). Leave built-in `explore` alone: `system` replaces its prompt.

## Doing

Work that follows a decided pattern runs on a cheaper tier. Cheapest first: **a script** (sed, a codemod, ast-grep, a shell loop) when no item needs judgment, at zero model tokens per item; then a **worker subagent** (haiku or Flash, low effort) when each item needs a little reading. The strong model writes the pattern and checks the result, never the repetitions.

| Work | Tier | What makes it safe |
|---|---|---|
| Mechanical refactor: rename, move, apply a decided pattern, lint fixes | script, else worker | pattern fixed upstream; tests and lint verify |
| Checklist audit: frontmatter, headers, missing tests, deprecated APIs, drift | script, else worker | yes/no per item against a written checklist |
| Repetitive loop: same edit over N files, call-site migration, fixtures, bumps | script, else worker per batch | one worked example plus an acceptance command |
| Waiting on a job | a script with bounded output | no judgment at all |

- **Do item one yourself** (or a spec with one worked example) plus the acceptance command.
- **Verification is a command**, never the worker's word; review `git diff --stat` and the check, and read only the diffs that failed or look odd.
- **Batch by files**, independent batches in parallel; an item that fails twice comes back up.
- **Not delegable:** design judgment, behaviour across modules, security-sensitive code, or a spec you could not write down.
- **When the main session is already the cheap model**, invert it: get the spec from a stronger subagent or session, execute on the main model. Worker in [RECIPES §2](RECIPES.md#2-claude-code-agents).
