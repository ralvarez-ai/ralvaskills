import type { NavItem } from '../components/Header';
import type { RailItem } from '../components/Rail';
import type { FilmStepOption } from '../components/ui/FilmControl';
import { type ProfileSignal, profile } from './facts';

export type ApprovalState = 'pending' | 'allowed' | 'denied';
export type FilePhase = 'all' | 'new' | 'install';
export type ToolTier = 'all' | 'ro' | 'de' | 'res';
export type StackPresetId = 'go' | 'nextjs' | 'python' | 'android' | 'ros2';
export type SourceScenarioId = 'trusted' | 'untrusted' | 'private' | 'ambiguous';
export type ClientHubId = 'claude' | 'opencode' | 'agents';

export interface StackPreset {
  id: StackPresetId;
  label: string;
  dirLabel: string;
  projectRoot: string;
  real: boolean;
  useRealProfileVersions?: boolean;
  signals: readonly ProfileSignal[];
  skills: readonly string[];
  pinned: string;
}

export interface ClientHub {
  id: ClientHubId;
  folder: string;
  label: string;
  countLabel: string;
}

export interface CodingClient {
  id: string;
  name: string;
  hub: ClientHubId;
  mcpFile: string;
  globalDir: string;
  toolsTier: string;
  mcpCmd: string;
  writesEnabled: boolean;
  note: string;
}

/** Teal & Sand browser chrome colors (matches index.html <meta name="theme-color">). */
export const THEME_COLORS = {
  light: '#f6f1e7',
  dark: '#0d1514',
} as const;

export const NAV_ITEMS: NavItem[] = [
  { label: 'How it works', href: '#top', optional: true },
  { label: 'Catalogue', href: '#catalogue', optional: true },
  { label: 'Showcase', href: '#showcase', optional: true },
  { label: 'Trade-off', href: '#trade', optional: true },
  { label: 'Install', href: '#start' },
];

export const PAGE_SECTIONS: RailItem[] = [
  { id: 'top', label: 'The loop' },
  { id: 'writes', label: 'What it writes' },
  { id: 'files', label: 'rsk new' },
  { id: 'catalogue', label: 'Catalogue' },
  { id: 'showcase', label: 'Showcase' },
  { id: 'tools', label: 'Tools' },
  { id: 'sources', label: 'Source chain' },
  { id: 'profile', label: 'Detection' },
  { id: 'this-repo', label: 'Real file' },
  { id: 'commands', label: 'Commands' },
  { id: 'trade', label: 'Trade-off' },
  { id: 'start', label: 'Install' },
  { id: 'faq', label: 'FAQ' },
];

export const HERO_STEPS: FilmStepOption[] = [
  { label: '01 Profile', at: 1300, phase: 1 },
  { label: '02 Approve', at: 3200, phase: 2 },
  { label: '03 Install', at: 5900, phase: 3 },
];

export const MANIFEST_STEPS: FilmStepOption[] = [
  { label: '01 rsk new', at: 1300, phase: 1 },
  { label: '02 install_skills', at: 3700, phase: 2 },
  { label: '03 rsk pin', at: 5400, phase: 3 },
];

export const UNTOUCHED_FILES = ['go.mod', 'Dockerfile', 'cmd/demo/main.go'] as const;

export const NEW_FILES: readonly (readonly [string, string, (readonly number[])?])[] = [
  ['.rsk/rsk.mod', 'The manifest: which tools, which skills, which are pinned. Commit it.'],
  ['.rsk/CLAUDE.md', 'Imports for pinned skills; empty until you pin one. Commit it.', [1]],
  [
    'CLAUDE.md',
    'Starts with @AGENTS.md, then @.rsk/CLAUDE.md, then a short note for the agent.',
    [0, 1, 3, 4, 5, 6, 7],
  ],
  ['AGENTS.md', 'A skeleton, only when the project has none. An existing one is never touched.', [0]],
  ['.mcp.json', 'Registers rsk mcp for Claude Code.', [6]],
  ['opencode.json', 'Registers rsk mcp for OpenCode.'],
  [
    '.agents/mcp_config.json',
    'Registers rsk mcp for Antigravity. Kimi, Droid, Gemini, Qwen, Cursor and Amp write their own file; the README lists all ten.',
  ],
];

export const INSTALL_FILES: readonly (readonly [string, string])[] = [
  ['.rsk/rsk.lock', 'Exact versions and sources. Commit it, like go.sum.'],
  ['.claude/skills/<name>', 'A symlink into rsk’s cache under ~/.config/rsk/. OpenCode reads the same folder.'],
  [
    '.agents/skills/<name>',
    'The shared Agent Skills path: Codex, Antigravity, Kimi, Droid, Gemini, Qwen, Cursor and Amp read it, so one link serves them all.',
  ],
];

export const FILE_PHASE_OPTIONS: readonly { id: FilePhase; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'new', label: 'rsk new (7)' },
  { id: 'install', label: 'rsk install (3)' },
];

export const TOOL_ANNOTATIONS = {
  ro: 'readOnlyHint: true\ndestructiveHint: false\nidempotentHint: true',
  de: 'readOnlyHint: false\ndestructiveHint: true\n_meta: anthropic/\n  requiresUserInteraction',
} as const;

export const TOOL_TIER_OPTIONS: readonly { id: ToolTier; label: string }[] = [
  { id: 'all', label: 'All (10)' },
  { id: 'ro', label: 'Read-only (6)' },
  { id: 'de', label: 'Write-guarded (3)' },
  { id: 'res', label: 'Resource (1)' },
];

export const STACK_PRESETS: readonly StackPreset[] = [
  {
    id: 'go',
    label: 'Go + Docker CLI',
    dirLabel: '~/demo — a Go project',
    projectRoot: '/tmp/rsk-demo-go',
    real: true,
    useRealProfileVersions: true,
    signals: profile.signals,
    skills: ['go-architect', 'docker-architect', 'cli-tool-architect'],
    pinned: 'go-architect',
  },
  {
    id: 'nextjs',
    label: 'Next.js + Postgres',
    dirLabel: '~/storefront — a Next.js app',
    projectRoot: '/tmp/rsk-demo-next',
    real: false,
    signals: [
      { kind: 'framework:nextjs', proof: 'next.config.ts' },
      { kind: 'data:postgres', proof: 'db/schema.sql' },
      { kind: 'infra:ci', proof: '.github/workflows/ci.yml' },
    ],
    skills: ['nextjs-architect', 'react-architect', 'sql-architect', 'ci-cd-architect'],
    pinned: 'nextjs-architect',
  },
  {
    id: 'python',
    label: 'Python + FastAPI + gRPC',
    dirLabel: '~/billing-svc — a Python service',
    projectRoot: '/tmp/rsk-demo-py',
    real: false,
    signals: [
      { kind: 'language:python', proof: 'pyproject.toml' },
      { kind: 'protocol:grpc', proof: 'proto/billing.proto' },
      { kind: 'infra:docker', proof: 'Dockerfile' },
    ],
    skills: ['python-architect', 'fastapi-architect', 'grpc-architect', 'docker-architect'],
    pinned: 'python-architect',
  },
  {
    id: 'android',
    label: 'Android + Kotlin',
    dirLabel: '~/wallet-app — a native Android app',
    projectRoot: '/tmp/rsk-demo-android',
    real: false,
    signals: [
      { kind: 'language:kotlin', proof: 'app/src/main/java/App.kt' },
      { kind: 'framework:android', proof: 'app/src/main/AndroidManifest.xml' },
      { kind: 'infra:ci', proof: '.github/workflows/ci.yml' },
    ],
    skills: ['android-architect', 'kotlin-architect', 'ci-cd-architect'],
    pinned: 'android-architect',
  },
  {
    id: 'ros2',
    label: 'ROS 2 + Docker',
    dirLabel: '~/rover-nav — a ROS 2 workspace',
    projectRoot: '/tmp/rsk-demo-ros2',
    real: false,
    signals: [
      { kind: 'language:python', proof: 'package.xml' },
      { kind: 'infra:docker', proof: 'Dockerfile' },
      { kind: 'infra:ci', proof: '.github/workflows/ci.yml' },
    ],
    skills: ['ros2-architect', 'docker-architect', 'ci-cd-architect'],
    pinned: 'ros2-architect',
  },
];

export interface SourceScenario {
  id: SourceScenarioId;
  label: string;
  tone: 'ok' | 'danger' | 'info' | 'warn';
  command: string;
  verdict: string;
  detail: string;
  steps: readonly { stage: string; value: string; tone: 'ok' | 'danger' | 'info' | 'warn' | 'muted' }[];
  output: string;
}

export const SOURCE_SCENARIOS: readonly SourceScenario[] = [
  {
    id: 'trusted',
    label: 'Trusted upstream',
    tone: 'ok',
    command: 'rsk install @android/skills/r8-analyzer',
    verdict: 'Resolved & locked (v2)',
    detail:
      'Declared once and trusted at a terminal. The hardened git runner fetches only the skill subtree and records commit, tree, and path in rsk.lock.',
    steps: [
      { stage: '01 Identity', value: '@android/skills/r8-analyzer', tone: 'info' },
      { stage: '02 Trust gate', value: 'Granted (URL match)', tone: 'ok' },
      { stage: '03 Transport', value: 'Bare clone · no symlinks', tone: 'ok' },
      { stage: '04 Lock v2', value: 'commit + tree + path', tone: 'ok' },
      { stage: '05 Digest', value: 'Unpinned · loads on demand', tone: 'muted' },
    ],
    output: `# .rsk/rsk.lock (version 2)
["@android/skills/r8-analyzer"]
source = "@android/skills"
transport = "git"
path = "skills/performance/r8-analyzer"
tree = "<git-tree-sha>"`,
  },
  {
    id: 'untrusted',
    label: 'Untrusted git source',
    tone: 'danger',
    command: 'rsk install @android/skills/r8-analyzer',
    verdict: 'Refused before network',
    detail:
      'add_source and rsk source add always register untrusted. The gate runs inside the fetch path, so CLI, MCP, and lock restore all stop before contacting the remote.',
    steps: [
      { stage: '01 Identity', value: '@android/skills/r8-analyzer', tone: 'info' },
      { stage: '02 Trust gate', value: 'No grant in trust.json', tone: 'danger' },
      { stage: '03 Transport', value: 'Not invoked', tone: 'muted' },
      { stage: '04 Lock v2', value: 'Unchanged', tone: 'muted' },
      { stage: '05 Next step', value: 'Human runs TTY command', tone: 'warn' },
    ],
    output: `error: source @android/skills is not trusted
run this yourself in an interactive terminal:
  rsk source trust @android/skills`,
  },
  {
    id: 'private',
    label: 'Private source (--private)',
    tone: 'info',
    command: 'rsk pin @acme/skills/internal-runbook',
    verdict: 'Isolated to local overlay',
    detail:
      'Private sources use your own SSH key or git credential helper — rsk stores zero secrets. They are hidden from catalog, search, and MCP, and pins stay out of committed files.',
    steps: [
      { stage: '01 Identity', value: '@acme/skills/internal-runbook', tone: 'info' },
      { stage: '02 Trust gate', value: 'Granted · private=true', tone: 'ok' },
      { stage: '03 MCP surface', value: 'Invisible', tone: 'info' },
      { stage: '04 Manifest', value: '.rsk/rsk.local.mod + .lock', tone: 'info' },
      { stage: '05 Digest', value: '.rsk/SKILLS.local.md (excluded)', tone: 'ok' },
    ],
    output: `# .git/info/exclude (managed by rsk)
.rsk/rsk.local.mod
.rsk/rsk.local.lock
.rsk/SKILLS.local.md
.claude/skills/internal-runbook`,
  },
  {
    id: 'ambiguous',
    label: 'Duplicate bare name',
    tone: 'warn',
    command: 'rsk resolve security-review',
    verdict: 'Fail closed — qualify ref',
    detail:
      'There is no silent source priority. If two sources claim the same bare name — or if any declared source cannot be consulted — resolution fails and names both.',
    steps: [
      { stage: '01 Identity', value: 'security-review (bare)', tone: 'warn' },
      { stage: '02 Chain query', value: 'Queries every source', tone: 'info' },
      { stage: '03 Collision', value: '2 sources claim the name', tone: 'warn' },
      { stage: '04 Fallback', value: 'Forbidden (fail closed)', tone: 'danger' },
      { stage: '05 Fix', value: '@owner/repo/security-review', tone: 'ok' },
    ],
    output: `error: ambiguous skill "security-review"
found in @ralvarez-ai/ralvaskills and @getsentry/skills
pass a qualified reference: @owner/repo/security-review`,
  },
];

export interface UpstreamPack {
  id: string;
  repo: string;
  kind: 'built-in' | 'external';
  tier: string;
  summary: string;
  command: string;
}

export const UPSTREAM_PACKS: readonly UpstreamPack[] = [
  {
    id: '@anthropics/skills',
    repo: 'github.com/anthropics/skills',
    kind: 'built-in',
    tier: 'Built-in git',
    summary: 'Document skills (docx, xlsx, pdf, pptx), frontend-design, and find-docs. Trusted for its exact URL.',
    command: 'rsk install @anthropics/skills/frontend-design',
  },
  {
    id: '@android/skills',
    repo: 'github.com/android/skills',
    kind: 'external',
    tier: 'Tier 1 · Apache-2.0',
    summary:
      '46 skills: R8, ANR, bitmap memory, edge-to-edge, intent/JNI/permission security, Play Billing, Nav 3, Wear, and XR.',
    command: 'rsk source add @android/skills && rsk source trust @android/skills',
  },
  {
    id: '@kotlin/kotlin-agent-skills',
    repo: 'github.com/Kotlin/kotlin-agent-skills',
    kind: 'external',
    tier: 'Tier 1 · Official',
    summary: 'Kotlin Multiplatform, Gradle tooling, coroutines, and backend patterns complementing kotlin-architect.',
    command: 'rsk source add @kotlin/kotlin-agent-skills && rsk source trust @kotlin/kotlin-agent-skills',
  },
  {
    id: '@remotion-dev/skills',
    repo: 'github.com/remotion-dev/skills',
    kind: 'external',
    tier: 'Tier 1 · Official',
    summary: 'Programmatic video motion, composition, and rendering patterns alongside remotion-architect.',
    command: 'rsk source add @remotion-dev/skills && rsk source trust @remotion-dev/skills',
  },
  {
    id: '@microsoft/playwright-cli',
    repo: 'github.com/microsoft/playwright-cli',
    kind: 'external',
    tier: 'Tier 1 · Official',
    summary: 'Browser automation, selector inspection, and test generation paired with app-reviewer.',
    command: 'rsk source add @microsoft/playwright-cli && rsk source trust @microsoft/playwright-cli',
  },
  {
    id: '@getsentry/skills',
    repo: 'github.com/getsentry/skills',
    kind: 'external',
    tier: 'Tier 2 · Official',
    summary: 'Error-tracking, security review, and skill-scanner — useful with Sentry-compatible GlitchTip.',
    command: 'rsk source add @getsentry/skills && rsk source trust @getsentry/skills',
  },
];

export const CLIENT_HUBS: readonly ClientHub[] = [
  { id: 'claude', folder: '.claude/skills/', label: 'Claude Code native', countLabel: '1 client' },
  { id: 'opencode', folder: '.opencode/skills/', label: 'OpenCode native', countLabel: '1 client' },
  { id: 'agents', folder: '.agents/skills/', label: 'Shared Agent Skills', countLabel: '1 link · 8 clients' },
];

/** Exact adapter paths verified against internal/tool/*.go and README.md. */
export const CODING_CLIENTS: readonly CodingClient[] = [
  {
    id: 'claude-code',
    name: 'Claude Code',
    hub: 'claude',
    mcpFile: '.mcp.json',
    globalDir: '~/.claude/skills/',
    toolsTier: '9 tools · asks you on writes',
    mcpCmd: 'rsk mcp',
    writesEnabled: true,
    note: 'Also links .rsk/CLAUDE.md for pinned skills and seeds AGENTS.md once.',
  },
  {
    id: 'opencode',
    name: 'OpenCode',
    hub: 'opencode',
    mcpFile: 'opencode.json',
    globalDir: '~/.config/opencode/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Adds .rsk/SKILLS.md to instructions; also reads .claude/skills/ for compatibility.',
  },
  {
    id: 'codex',
    name: 'Codex',
    hub: 'agents',
    mcpFile: '.codex/config.toml',
    globalDir: '~/.agents/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Registers [mcp_servers.rsk] in TOML.',
  },
  {
    id: 'antigravity',
    name: 'Antigravity',
    hub: 'agents',
    mcpFile: '.agents/mcp_config.json',
    globalDir: '~/.gemini/config/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Shared across Antigravity App, IDE, and CLI.',
  },
  {
    id: 'kimi',
    name: 'Kimi Code',
    hub: 'agents',
    mcpFile: '.kimi-code/mcp.json',
    globalDir: '~/.kimi-code/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Honors $KIMI_CODE_HOME/skills when set.',
  },
  {
    id: 'droid',
    name: 'Factory Droid',
    hub: 'agents',
    mcpFile: '.factory/mcp.json',
    globalDir: '~/.factory/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Discovers project skills on demand from .agents/skills/.',
  },
  {
    id: 'gemini',
    name: 'Gemini CLI',
    hub: 'agents',
    mcpFile: '.gemini/settings.json',
    globalDir: '~/.gemini/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Writes mcpServers.rsk inside .gemini/settings.json.',
  },
  {
    id: 'qwen',
    name: 'Qwen Code',
    hub: 'agents',
    mcpFile: '.qwen/settings.json',
    globalDir: '~/.qwen/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Writes mcpServers.rsk inside .qwen/settings.json.',
  },
  {
    id: 'cursor',
    name: 'Cursor CLI',
    hub: 'agents',
    mcpFile: '.cursor/mcp.json',
    globalDir: '~/.cursor/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Reads shared project skills from .agents/skills/.',
  },
  {
    id: 'amp',
    name: 'Sourcegraph Amp',
    hub: 'agents',
    mcpFile: '.amp/settings.json',
    globalDir: '~/.config/agents/skills/',
    toolsTier: '6 read-only tools',
    mcpCmd: 'rsk mcp --read-only',
    writesEnabled: false,
    note: 'Registers under the dotted key "amp.mcpServers".',
  },
];
