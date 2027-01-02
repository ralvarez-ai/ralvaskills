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

oc_cfg_files=(
  "$proj/opencode.json" "$proj/opencode.jsonc"
  "$proj/.opencode/opencode.json" "$proj/.opencode/opencode.jsonc"
  "$oc_global/opencode.json" "$oc_global/opencode.jsonc"
)
oc_plugin_dirs=(
  "$proj/.opencode/plugins" "$proj/.opencode/plugin"
  "$oc_global/plugins" "$oc_global/plugin"
)
claude_json_files=("$HOME/.claude.json")
if [ "$claude_dir/.claude.json" != "$HOME/.claude.json" ]; then
  claude_json_files+=("$claude_dir/.claude.json")
fi
cc_settings_files=(
  "$claude_dir/settings.json" "$claude_dir/settings.local.json"
  "$proj/.claude/settings.json" "$proj/.claude/settings.local.json"
)
cc_mcp_json="$proj/.mcp.json"
installed_plugins_json="$claude_dir/plugins/installed_plugins.json"

# Structured config query helper (JSON/JSONC/TOML; avoids matching comments, docs, or deny lists).
# Prints key=value status lines for Claude Code and OpenCode tool checks.
audit_query() {
  has python3 || return 1
  python3 - "$proj" "$installed_plugins_json" "$cc_mcp_json" \
    -- "${cc_settings_files[@]}" \
    -- "${claude_json_files[@]}" \
    -- "${oc_cfg_files[@]}" \
    -- "${oc_plugin_dirs[@]}" <<'PY'
import json, os, re, sys

try:
    import tomllib
except ImportError:
    tomllib = None

TOKEN_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)
TRAILING_COMMA_RE = re.compile(r'("(?:\\.|[^"\\])*")|,\s*([}\]])')
RTK_CMD_RE = re.compile(r'(?:^|[\s/\'";&|])rtk(?:[-_][A-Za-z0-9]+)?(?:\s|$|[\'";&|])')
CG_PROMPT_HOOK_RE = re.compile(r'(?:^|[\s/\'";&|])codegraph\s+prompt-hook(?:\s|$|[\'";&|])')

def load_structured(path):
    if not os.path.isfile(path):
        return None
    try:
        if path.lower().endswith(".toml"):
            if tomllib is None:
                return None
            with open(path, "rb") as f:
                data = tomllib.load(f)
            return data if isinstance(data, dict) else None
        with open(path, encoding="utf-8") as f:
            text = f.read()
        stripped = TOKEN_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else '', text)
        stripped = TRAILING_COMMA_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), stripped)
        data = json.loads(stripped)
        return data if isinstance(data, dict) else None
    except Exception:
        return None

def iter_mcp_maps(data, proj):
    if not isinstance(data, dict):
        return
    if isinstance(data.get("mcpServers"), dict):
        yield data["mcpServers"]
    if isinstance(data.get("projects"), dict):
        pcfg = data["projects"].get(proj)
        if isinstance(pcfg, dict) and isinstance(pcfg.get("mcpServers"), dict):
            yield pcfg["mcpServers"]

def iter_hook_commands(data):
    hooks = data.get("hooks") if isinstance(data, dict) else None
    if not isinstance(hooks, dict):
        return
    for entries in hooks.values():
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            handlers = entry.get("hooks")
            if not isinstance(handlers, list):
                continue
            for h in handlers:
                if not isinstance(h, dict):
                    continue
                htype = h.get("type", "command")
                if htype in ("command", None, ""):
                    cmd = h.get("command")
                    if isinstance(cmd, str) and cmd:
                        yield cmd

def has_plugin_ref(data, needle):
    if not isinstance(data, dict):
        return False
    enabled = data.get("enabledPlugins")
    if isinstance(enabled, dict):
        for k, v in enabled.items():
            if isinstance(k, str) and needle in k.lower() and bool(v):
                return True
    for field in ("plugin", "plugins"):
        val = data.get(field)
        if isinstance(val, list):
            for item in val:
                if isinstance(item, str) and needle in item.lower():
                    return True
                if isinstance(item, dict):
                    name = item.get("name") or item.get("id") or ""
                    if isinstance(name, str) and needle in name.lower() and item.get("enabled", True):
                        return True
        elif isinstance(val, dict):
            for k, v in val.items():
                if isinstance(k, str) and needle in k.lower() and bool(v):
                    return True
    return False

def oc_mcp_servers(data):
    found = {}
    mcp = data.get("mcp") if isinstance(data, dict) else None
    if not isinstance(mcp, dict):
        return found
    servers = mcp.get("servers")
    if isinstance(servers, dict):
        for k, v in servers.items():
            if isinstance(v, dict):
                found[k] = v
    else:
        for k, v in mcp.items():
            if k != "servers" and isinstance(v, dict):
                found[k] = v
    return found

def dir_has_plugin_file(dirs, needle):
    for d in dirs:
        if not os.path.isdir(d):
            continue
        try:
            for entry in os.listdir(d):
                low = entry.lower()
                if needle in low and low.endswith((".js", ".ts", ".mjs", ".cjs", ".mts", ".cts")):
                    return True
        except OSError:
            continue
    return False

args = sys.argv[1:]
proj = args[0]
installed_path = args[1]
mcp_json_path = args[2]
rest = args[3:]
parts = []
cur = []
for a in rest:
    if a == "--":
        parts.append(cur)
        cur = []
    else:
        cur.append(a)
parts.append(cur)
_, cc_settings_paths, claude_json_paths, oc_cfg_paths, oc_plug_dirs = parts

cm_claude = False
rtk_claude = False
cg_claude = False
cg_always_load = False
cg_prompt_hook = False
cm_opencode = False
rtk_opencode = False
cg_opencode = False

inst = load_structured(installed_path)
if isinstance(inst, dict) and isinstance(inst.get("plugins"), dict):
    for k in inst["plugins"]:
        if isinstance(k, str) and "context-mode" in k.lower():
            cm_claude = True
        if isinstance(k, str) and "codegraph" in k.lower():
            cg_claude = True

for p in [mcp_json_path] + claude_json_paths + cc_settings_paths:
    data = load_structured(p)
    if data is None:
        continue
    if has_plugin_ref(data, "context-mode"):
        cm_claude = True
    for m in iter_mcp_maps(data, proj):
        for k, v in m.items():
            if not isinstance(v, dict):
                continue
            low = k.lower()
            if "context-mode" in low:
                cm_claude = True
            if "codegraph" in low:
                cg_claude = True
                if v.get("alwaysLoad") is True:
                    cg_always_load = True
    for cmd in iter_hook_commands(data):
        if RTK_CMD_RE.search(cmd):
            rtk_claude = True
        if CG_PROMPT_HOOK_RE.search(cmd):
            cg_prompt_hook = True

for p in oc_cfg_paths:
    data = load_structured(p)
    if data is None:
        continue
    if has_plugin_ref(data, "context-mode"):
        cm_opencode = True
    if has_plugin_ref(data, "rtk"):
        rtk_opencode = True
    servers = oc_mcp_servers(data)
    for k in servers:
        low = k.lower()
        if "context-mode" in low:
            cm_opencode = True
        if "codegraph" in low:
            cg_opencode = True

if dir_has_plugin_file(oc_plug_dirs, "context-mode"):
    cm_opencode = True
if dir_has_plugin_file(oc_plug_dirs, "rtk"):
    rtk_opencode = True

cg_load_state = "missing" if (cg_claude and not cg_always_load) else ("ok" if cg_claude else "none")
for k, v in (
    ("cm_claude", cm_claude),
    ("rtk_claude", rtk_claude),
    ("cg_claude", cg_claude),
    ("cg_prompt_hook", cg_prompt_hook),
    ("cm_opencode", cm_opencode),
    ("rtk_opencode", rtk_opencode),
    ("cg_opencode", cg_opencode),
):
    print(f"{k}={'1' if v else '0'}")
print(f"cg_load_state={cg_load_state}")
PY
}

cm_claude=0
rtk_claude=0
cg_claude=0
cg_prompt_hook=0
cm_opencode=0
rtk_opencode=0
cg_opencode=0
cg_load_state=none

if q_out="$(audit_query)"; then
  while IFS='=' read -r k v; do
    case "$k" in
      cm_claude) cm_claude="$v" ;;
      rtk_claude) rtk_claude="$v" ;;
      cg_claude) cg_claude="$v" ;;
      cg_prompt_hook) cg_prompt_hook="$v" ;;
      cm_opencode) cm_opencode="$v" ;;
      rtk_opencode) rtk_opencode="$v" ;;
      cg_opencode) cg_opencode="$v" ;;
      cg_load_state) cg_load_state="$v" ;;
    esac
  done <<<"$q_out"
fi

echo "== tools  ($proj)"
has claude && say INFO "claude" "$(claude --version 2>/dev/null | head -1)"
has opencode && say INFO "opencode" "$(opencode --version 2>/dev/null | head -1)"

# context-mode
if [ "$cm_claude" = 1 ]; then
  say OK "context-mode/claude" "plugin or MCP entry found"
else
  say GAP "context-mode/claude" "not installed (Claude Code plugin marketplace)"
fi
if has opencode; then
  if [ "$cm_opencode" = 1 ]; then say OK "context-mode/opencode" "configured"
  else say GAP "context-mode/opencode" "run: opencode plugin add context-mode"; fi
fi

# RTK
if has rtk && rtk gain >/dev/null 2>&1; then
  say OK "rtk" "$(rtk --version 2>/dev/null | head -1)"
  if [ "$rtk_claude" = 1 ]; then say OK "rtk/claude" "hook found"
  else say GAP "rtk/claude" "run: rtk init -g --hook-only"; fi
  if has opencode; then
    if [ "$rtk_opencode" = 1 ]; then say OK "rtk/opencode" "plugin found"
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
  if [ "$cg_claude" = 1 ]; then say OK "codegraph/claude" "MCP entry found"
  else say GAP "codegraph/claude" "run: codegraph install"; fi
  if [ "$cg_load_state" = "missing" ]; then
    say WARN "codegraph/claude" "no alwaysLoad: true on codegraph MCP entry; tool may be deferred behind tool search"
  fi
  if [ "$cg_prompt_hook" = 1 ]; then
    say WARN "codegraph/prompt-hook" "pastes source into prompts in indexed repos; remove the hook, keep the MCP tool"
  fi
  if has opencode; then
    if [ "$cg_opencode" = 1 ]; then say OK "codegraph/opencode" "MCP entry found"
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
# extract_imports FILE: emit whole-line @imports outside fenced code blocks
extract_imports() {
  awk '
    /^[[:space:]]{0,3}(`{3,}|~{3,})/ {
      line = $0
      sub(/^[[:space:]]+/, "", line)
      ch = substr(line, 1, 1)
      len = 0
      while (substr(line, len + 1, 1) == ch) len++
      if (!in_fence) {
        in_fence = 1
        fence_ch = ch
        fence_len = len
      } else if (ch == fence_ch && len >= fence_len) {
        rest = substr(line, len + 1)
        if (rest ~ /^[[:space:]]*$/) {
          in_fence = 0
          fence_ch = ""
          fence_len = 0
        }
      }
      next
    }
    !in_fence && /^@[^[:space:]]+/ { print }
  ' "$1" 2>/dev/null || true
}
# walk FILE DEPTH: count bytes, follow whole-line @imports (relative to the importing file)
walk() {
  local file="$1" depth="$2" line target bytes
  [ -f "$file" ] || return
  file="$(abs_path "$file")"
  if [[ "$seen_files" == *$'\n'"$file"$'\n'* ]]; then
    return
  fi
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
  done < <(extract_imports "$file")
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
TRAILING_COMMA_RE = re.compile(r'("(?:\\.|[^"\\])*")|,\s*([}\]])')

def load_jsonc(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    stripped = TOKEN_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else '', text)
    stripped = TRAILING_COMMA_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), stripped)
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
import json, os, re, shlex, sys

proj = sys.argv[1]
paths = sys.argv[2:]
inject_events = {"SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse"}
CG_PROMPT_HOOK_RE = re.compile(r'(?:^|[\s/\'";&|])codegraph\s+prompt-hook(?:\s|$|[\'";&|])')
ENV_ASSIGN_RE = re.compile(r'^[A-Za-z_][A-Za-z0-9_]*=')

def safe_cmd_label(cmd):
    if not cmd:
        return "(empty)"
    try:
        tokens = shlex.split(cmd)
    except ValueError:
        tokens = cmd.split()
    for tok in tokens:
        if ENV_ASSIGN_RE.match(tok):
            continue
        base = os.path.basename(tok)
        return base if base else "(command)"
    return "(command)"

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
                elif CG_PROMPT_HOOK_RE.search(cmd):
                    print(f"WARN  {'hook/' + event:<28} codegraph prompt-hook injects source ({rel})")
                elif event in inject_events:
                    label = safe_cmd_label(cmd)
                    print(f"INFO  {'hook/' + event:<28} check output size: {label} ({rel})")
if total_hooks == 0:
    print("OK    hooks                        none configured in Claude settings")
PY
fi

echo "== MCP servers"
if has python3; then
  python3 - "$proj" "$cc_mcp_json" "${claude_json_files[@]}" -- "${oc_cfg_files[@]}" <<'PY'
import json, os, re, sys

TOKEN_RE = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)
TRAILING_COMMA_RE = re.compile(r'("(?:\\.|[^"\\])*")|,\s*([}\]])')

def load_jsonc(p):
    try:
        with open(p, encoding="utf-8") as f:
            text = f.read()
        stripped = TOKEN_RE.sub(lambda m: m.group(0) if m.group(0).startswith('"') else '', text)
        stripped = TRAILING_COMMA_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), stripped)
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
    names |= {k for k, v in mj.items() if isinstance(v, dict)}
for cj in cc_state_files:
    c = load_jsonc(cj)
    if isinstance(c.get("mcpServers"), dict):
        names |= {k for k, v in c["mcpServers"].items() if isinstance(v, dict)}
    proj_cfg = c.get("projects", {}).get(proj) if isinstance(c.get("projects"), dict) else None
    if isinstance(proj_cfg, dict) and isinstance(proj_cfg.get("mcpServers"), dict):
        names |= {k for k, v in proj_cfg["mcpServers"].items() if isinstance(v, dict)}

oc = set()
for cfg in oc_cfgs:
    if not os.path.isfile(cfg):
        continue
    mcp = load_jsonc(cfg).get("mcp")
    if not isinstance(mcp, dict):
        continue
    servers = mcp.get("servers")
    if isinstance(servers, dict):
        oc |= {k for k, v in servers.items() if isinstance(v, dict)}
    else:
        oc |= {k for k, v in mcp.items() if k != "servers" and isinstance(v, dict)}

print(f"INFO  claude MCP servers           {len(names)}: {', '.join(sorted(names)) or '-'} (plugins not counted)")
print(f"INFO  opencode MCP servers         {len(oc)}: {', '.join(sorted(oc)) or '-'}")
if len(oc) > 5:
    print("WARN  opencode MCP servers         many servers: every tool schema loads each turn")
PY
fi
exit 0
