#!/usr/bin/env bash
# Read-only token audit for Claude Code and OpenCode.
# Usage: audit.sh [project-dir]   Prints OK / GAP / WARN / INFO lines; never changes anything.
set -uo pipefail

proj="$(cd "${1:-.}" && pwd)"
oc_global="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
claude_dir="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

say() { printf '%-5s %-28s %s\n' "$1" "$2" "$3"; }
has() { command -v "$1" >/dev/null 2>&1; }
abs_path() {
  if has realpath; then
    realpath "$1" 2>/dev/null || printf '%s\n' "$1"
  elif has python3; then
    python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$1"
  else
    printf '%s\n' "$1"
  fi
}
# grep_any PATTERN FILE...  -> true if any existing file matches
grep_any() {
  local pat="$1"; shift
  local f
  for f in "$@"; do [ -e "$f" ] && grep -rqs -- "$pat" "$f" && return 0; done
  return 1
}

oc_files=("$proj/opencode.json" "$proj/opencode.jsonc" "$proj/.opencode" "$oc_global")
oc_cfg_files=(
  "$proj/opencode.json" "$proj/opencode.jsonc"
  "$proj/.opencode/opencode.json" "$proj/.opencode/opencode.jsonc"
  "$oc_global/opencode.json" "$oc_global/opencode.jsonc"
)
claude_json_files=("$HOME/.claude.json")
if [ "$claude_dir/.claude.json" != "$HOME/.claude.json" ]; then
  claude_json_files+=("$claude_dir/.claude.json")
fi
cc_settings_files=(
  "$claude_dir/settings.json" "$claude_dir/settings.local.json"
  "$proj/.claude/settings.json" "$proj/.claude/settings.local.json"
)
cc_files=("${cc_settings_files[@]}" "${claude_json_files[@]}" "$proj/.mcp.json")

echo "== tools  ($proj)"
has claude && say INFO "claude" "$(claude --version 2>/dev/null | head -1)"
has opencode && say INFO "opencode" "$(opencode --version 2>/dev/null | head -1)"

# context-mode
if grep_any 'context-mode' "$claude_dir/plugins/installed_plugins.json" "${cc_files[@]}"; then
  say OK "context-mode/claude" "plugin or MCP entry found"
else
  say GAP "context-mode/claude" "not installed (Claude Code plugin marketplace)"
fi
if has opencode; then
  if grep_any 'context-mode' "${oc_files[@]}"; then say OK "context-mode/opencode" "configured"
  else say GAP "context-mode/opencode" "run: opencode plugin add context-mode"; fi
fi

# RTK
if has rtk && rtk gain >/dev/null 2>&1; then
  say OK "rtk" "$(rtk --version 2>/dev/null | head -1)"
  if grep_any 'rtk' "${cc_files[@]}"; then say OK "rtk/claude" "hook found"
  else say GAP "rtk/claude" "run: rtk init -g --hook-only"; fi
  if has opencode; then
    if grep_any 'rtk' "${oc_files[@]}"; then say OK "rtk/opencode" "plugin found"
    else say GAP "rtk/opencode" "run: rtk init -g --opencode --hook-only"; fi
  fi
elif has rtk; then
  say WARN "rtk" "binary present but 'rtk gain' fails: likely the unrelated crates.io rtk"
else
  say GAP "rtk" "not installed (github.com/rtk-ai/rtk)"
fi

# CodeGraph
if has codegraph; then
  say OK "codegraph" "$(codegraph --version 2>/dev/null | head -1)"
  if grep_any 'codegraph' "${cc_files[@]}"; then say OK "codegraph/claude" "MCP entry found"
  else say GAP "codegraph/claude" "run: codegraph install"; fi
  if has python3; then
    cg_status=$(python3 - "$proj" "$proj/.mcp.json" "${claude_json_files[@]}" <<'PY'
import json, os, sys
proj = sys.argv[1]
paths = sys.argv[2:]
found = False
always_load = False
for p in paths:
    if not os.path.isfile(p):
        continue
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        continue
    maps = [data.get("mcpServers")]
    if isinstance(data.get("projects"), dict):
        proj_cfg = data["projects"].get(proj)
        if isinstance(proj_cfg, dict):
            maps.append(proj_cfg.get("mcpServers"))
    for m in maps:
        if isinstance(m, dict) and isinstance(m.get("codegraph"), dict):
            found = True
            if m["codegraph"].get("alwaysLoad") is True:
                always_load = True
if found and not always_load:
    print("missing")
elif found:
    print("ok")
PY
)
    if [ "$cg_status" = "missing" ]; then
      say WARN "codegraph/claude" "no alwaysLoad: true on codegraph MCP entry; tool may be deferred behind tool search"
    fi
  fi
  if grep_any 'codegraph prompt-hook' "${cc_files[@]}"; then
    say WARN "codegraph/prompt-hook" "pastes source into prompts in indexed repos; remove the hook, keep the MCP tool"
  fi
  if has opencode; then
    if grep_any 'codegraph' "${oc_files[@]}"; then say OK "codegraph/opencode" "MCP entry found"
    else say GAP "codegraph/opencode" "run: codegraph install"; fi
  fi
  if [ -d "$proj/.codegraph" ]; then say OK "codegraph/index" ".codegraph/ present"
  else say GAP "codegraph/index" "run in project: codegraph init"; fi
else
  say GAP "codegraph" "not installed (npm i -g @colbymchenry/codegraph)"
fi

# Explore override
explore=""
for f in "$proj/.claude/agents/Explore.md" "$claude_dir/agents/Explore.md"; do
  [ -f "$f" ] && explore="$f" && break
done
if [ -n "$explore" ]; then
  say OK "explore-agent" "$(grep -m1 '^model:' "$explore" || echo 'no model: line') ($explore)"
else
  say GAP "explore-agent" "built-in Explore runs on the main model; add Explore.md with model: haiku"
fi

echo "== always-loaded instructions"
total=0
seen_files=$'\n'
# walk FILE DEPTH: count bytes, follow whole-line @imports (relative to the importing file)
walk() {
  local file="$1" depth="$2" line target bytes
  [ -f "$file" ] || return
  file="$(abs_path "$file")"
  case "$seen_files" in
    *$'\n'"$file"$'\n'*) return ;;
  esac
  seen_files="${seen_files}${file}"$'\n'
  bytes=$(wc -c <"$file" | tr -d '[:space:]')
  total=$((total + bytes))
  say INFO "~$((bytes / 4)) tok" "${file#"$proj"/}"
  case "$file" in *SKILL.md) say WARN "skill body at start" "${file#"$proj"/} (use the skill index instead)";; esac
  [ "$depth" -ge 5 ] && return
  while IFS= read -r line; do
    target="${line#@}"; target="${target%%[[:space:]]*}"
    case "$target" in \~/*) target="$HOME/${target#\~/}";; /*) ;; *) target="$(dirname "$file")/$target";; esac
    walk "$target" $((depth + 1))
  done < <(grep -E '^@[^[:space:]]+' "$file" 2>/dev/null || true)
}
walk "$claude_dir/CLAUDE.md" 0
walk "$proj/CLAUDE.md" 0
walk "$proj/AGENTS.md" 0
if has python3; then
  while IFS= read -r inst; do
    [ -n "$inst" ] && walk "$inst" 1
  done < <(python3 - "${oc_cfg_files[@]}" <<'PY'
import glob, json, os, re, sys

TOKEN_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)

def load_jsonc(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    stripped = TOKEN_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else '', text)
    stripped = re.sub(r',\s*([}\]])', r'\1', stripped)
    return json.loads(stripped)

for cfg in sys.argv[1:]:
    if not os.path.isfile(cfg):
        continue
    try:
        data = load_jsonc(cfg)
    except Exception:
        continue
    items = data.get("instructions")
    if not isinstance(items, list):
        continue
    base = os.path.dirname(os.path.abspath(cfg))
    for item in items:
        if not isinstance(item, str) or not item:
            continue
        if item.startswith("~/"):
            path = os.path.expanduser(item)
        elif os.path.isabs(item):
            path = item
        else:
            path = os.path.join(base, item)
        if glob.has_magic(path):
            for match in sorted(glob.glob(path, recursive=True)):
                if os.path.isfile(match):
                    print(match)
        elif os.path.isfile(path):
            print(path)
PY
)
fi
tok=$((total / 4))
if [ "$tok" -gt 4000 ]; then say WARN "always-loaded total" "~$tok tok per session start"
else say OK "always-loaded total" "~$tok tok per session start"; fi

echo "== hooks"
if has python3; then
  python3 - "$proj" "${cc_settings_files[@]}" <<'PY'
import json, os, sys

proj = sys.argv[1]
paths = sys.argv[2:]
inject_events = {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse"}
total_hooks = 0
for p in paths:
    if not os.path.isfile(p):
        continue
    try:
        with open(p, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        continue
    hooks = data.get("hooks")
    if not isinstance(hooks, dict):
        continue
    rel = p[len(proj) + 1:] if p.startswith(proj + os.sep) else p
    for event, entries in hooks.items():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            handlers = entry.get("hooks") if isinstance(entry, dict) else None
            if not isinstance(handlers, list):
                continue
            for h in handlers:
                if not isinstance(h, dict):
                    continue
                total_hooks += 1
                htype = h.get("type", "command")
                cmd = h.get("command") or h.get("prompt") or ""
                if htype in ("prompt", "agent"):
                    print(f"WARN  {'hook/' + event:<28} {htype} hook spends model tokens every fire ({rel})")
                elif "codegraph prompt-hook" in cmd:
                    print(f"WARN  {'hook/' + event:<28} codegraph prompt-hook injects source ({rel})")
                elif event in inject_events:
                    label = (cmd[:60] + "...") if len(cmd) > 60 else cmd
                    print(f"INFO  {'hook/' + event:<28} check output size: {label} ({rel})")
if total_hooks == 0:
    print("OK    hooks                        none configured in Claude settings")
PY
fi

echo "== MCP servers"
if has python3; then
  python3 - "$proj" "$proj/.mcp.json" "${claude_json_files[@]}" -- "${oc_cfg_files[@]}" <<'PY'
import json, os, re, sys

TOKEN_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)

def load_jsonc(p):
    try:
        with open(p, encoding="utf-8") as f:
            text = f.read()
        stripped = TOKEN_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else '', text)
        stripped = re.sub(r',\s*([}\]])', r'\1', stripped)
        data = json.loads(stripped)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

args = sys.argv[1:]
sep = args.index("--")
proj = args[0]
cc_mcp_json = args[1]
cc_state_files = args[2:sep]
oc_cfgs = args[sep + 1:]

names = set()
mj = load_jsonc(cc_mcp_json).get("mcpServers")
if isinstance(mj, dict):
    names |= set(mj)
for cj in cc_state_files:
    c = load_jsonc(cj)
    if isinstance(c.get("mcpServers"), dict):
        names |= set(c["mcpServers"])
    proj_cfg = c.get("projects", {}).get(proj) if isinstance(c.get("projects"), dict) else None
    if isinstance(proj_cfg, dict) and isinstance(proj_cfg.get("mcpServers"), dict):
        names |= set(proj_cfg["mcpServers"])

oc = set()
for cfg in oc_cfgs:
    if not os.path.isfile(cfg):
        continue
    mcp = load_jsonc(cfg).get("mcp")
    if not isinstance(mcp, dict):
        continue
    servers = mcp.get("servers")
    if isinstance(servers, dict):
        oc |= set(servers)
    else:
        oc |= {k for k in mcp if k != "servers"}

print(f"INFO  claude MCP servers           {len(names)}: {', '.join(sorted(names)) or '-'} (plugins not counted)")
print(f"INFO  opencode MCP servers         {len(oc)}: {', '.join(sorted(oc)) or '-'}")
if len(oc) > 5:
    print("WARN  opencode MCP servers         many servers: every tool schema loads each turn")
PY
fi
exit 0